#!/usr/bin/env python3
"""Flag candidate LLM-writing tells in a text file.

Matches the literal phrases from references/claudisms.json plus the extra
patterns in references/house-rules.json, and reports each hit with its line,
column, entry id, and the catalog's note. Hits are candidates for a human or
model to judge (literal "hold the door" is fine; "hold a tension" is not).
Structural tics such as negative parallelism or stacked staccato sentences
cannot be found this way and are not reported.

Usage:
    scan.py FILE [FILE ...]
    scan.py -            (read stdin)
    scan.py --json FILE  (machine-readable output)
"""

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = SKILL_DIR / "references" / "claudisms.json"
HOUSE_RULES_PATH = SKILL_DIR / "references" / "house-rules.json"

# Catalog entries whose rule is replaced by house-rules.json or does not apply
# outside the original author's publication.
SKIPPED_CATALOG_IDS = {"em-dashes", "emojis", "essays", "arrow-glyph"}

# Aliases containing these are templates ("the whole [X]") and are left to
# reading by eye. Trailing ellipses and colons are trimmed before this check.
TEMPLATE_MARKERS = ("[", "]")
TRAILING_TRIM = "\u2026.: "

NOTE_MAX_CHARS = 160
TAG_RE = re.compile(r"<[^>]+>")
SUFFIXES = r"(?:s|es|d|ed|ing)?"


def strip_tags(text):
    return TAG_RE.sub("", text)


def short_note(definition):
    note = strip_tags(definition).lstrip("- ").strip()
    if len(note) > NOTE_MAX_CHARS:
        note = note[: NOTE_MAX_CHARS - 3].rstrip() + "..."
    return note


def literal_alias(alias, display):
    """Return the matchable phrase for an alias, or None if it has none."""
    # Phrase entries open their display heading with a quoted phrase;
    # descriptive entries ("Stacked staccato sentences") do not.
    if not display.startswith('"'):
        return None
    phrase = alias.rstrip(TRAILING_TRIM)
    if not phrase or any(marker in phrase for marker in TEMPLATE_MARKERS):
        return None
    return phrase


def phrase_pattern(phrase):
    words = phrase.split()
    escaped = [re.escape(w) for w in words]
    if len(words) == 1 and words[0].isalpha():
        # Single words also match inflections: delve, delves, delving.
        stem = words[0][:-1] if words[0].endswith("e") else words[0]
        escaped = [re.escape(stem) + (r"(?:e|es|ed|ing)" if stem != words[0] else SUFFIXES)]
    body = r"\s+".join(escaped)
    return re.compile(r"(?<![\w'])" + body + r"(?![\w'])", re.IGNORECASE)


def load_rules():
    rules = []
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for term in catalog["terms"]:
        if term["id"] in SKIPPED_CATALOG_IDS:
            continue
        seen = set()
        for alias in term["aliases"]:
            phrase = literal_alias(alias, term["display"])
            if phrase is None or phrase.lower() in seen:
                continue
            seen.add(phrase.lower())
            rules.append(
                {
                    "id": term["id"],
                    "source": "claudisms",
                    "pattern": phrase_pattern(phrase),
                    "note": short_note(term["definition"]),
                }
            )
    house = json.loads(HOUSE_RULES_PATH.read_text(encoding="utf-8"))
    for rule in house["patterns"]:
        flags = 0 if rule.get("case_sensitive") else re.IGNORECASE
        rules.append(
            {
                "id": rule["id"],
                "source": "house",
                "pattern": re.compile(rule["regex"], flags),
                "note": rule["note"],
            }
        )
    return rules


FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
URL_RE = re.compile(r"\]\([^)\s]*\)|</?[A-Za-z!][^>]*>|<[^>\s]+>|\bhttps?://\S+")
CURLY_APOSTROPHE = "\u2019"


def masked_ranges(line):
    """Spans of a line that are code, link targets, URLs, or HTML tags."""
    return [m.span() for m in CODE_SPAN_RE.finditer(line)] + [
        m.span() for m in URL_RE.finditer(line)
    ]


def scan_text(text, rules):
    hits = []
    fence = None
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        fence_match = FENCE_RE.match(raw_line)
        if fence is None and fence_match:
            fence = fence_match.group(1)
            continue
        if fence is not None:
            # A fence closes on a run of the same character at least as long.
            if fence_match and fence_match.group(1)[0] == fence[0] and len(fence_match.group(1)) >= len(fence):
                fence = None
            continue
        # Same-length normalization so columns stay correct.
        line = raw_line.replace(CURLY_APOSTROPHE, "'")
        masks = masked_ranges(line)
        for rule in rules:
            for match in rule["pattern"].finditer(line):
                if any(lo <= match.start() < hi for lo, hi in masks):
                    continue
                hits.append(
                    {
                        "line": lineno,
                        "col": match.start() + 1,
                        "match": raw_line[match.start() : match.end()],
                        "id": rule["id"],
                        "source": rule["source"],
                        "note": rule["note"],
                    }
                )
    # Overlapping hits on one line (the catalog and house rules, or two
    # aliases of one entry) report once: the longest span, with every id.
    hits.sort(key=lambda h: (h["line"], h["col"], -len(h["match"])))
    merged = []
    for hit in hits:
        prev = merged[-1] if merged else None
        if (
            prev
            and prev["line"] == hit["line"]
            and hit["col"] < prev["col"] + len(prev["match"])
        ):
            if hit["id"] not in prev["id"].split(","):
                prev["id"] += "," + hit["id"]
            continue
        merged.append(hit)
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", help="files to scan, or - for stdin")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    rules = load_rules()
    report = {}
    failed = False
    for name in args.files:
        try:
            if name == "-":
                text = sys.stdin.read()
            else:
                text = Path(name).read_text(encoding="utf-8", errors="replace")
        except OSError as err:
            print(f"{name}: {err.strerror or err}", file=sys.stderr)
            failed = True
            continue
        report[name] = scan_text(text, rules)

    if args.json:
        json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        sys.exit(1 if failed else 0)

    total = 0
    for name, hits in report.items():
        total += len(hits)
        for hit in hits:
            print(f"{name}:{hit['line']}:{hit['col']}: [{hit['id']}] \"{hit['match']}\" - {hit['note']}")
    print(f"{total} candidate(s) in {len(report)} file(s)", file=sys.stderr)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
