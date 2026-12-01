# Coding Agent Rules

Working agreements and skills for a coding agent. `AGENTS.md` holds the rules; `CLAUDE.md` is a symlink to it, so agents that read either name get the same file. The `skills/` directory holds longer instructions the agent loads only when a task calls for them.

The rules cover what a model can't work out from the codebase: personal command shorthand, tone, how to report results, and when to ask rather than decide. They leave out general engineering advice the model already follows.

## Installation

Symlink the rules into your project root so you pick up changes to this repo:

```bash
ln -s /path/to/coding-agent-rules/AGENTS.md ./AGENTS.md
```

Or copy the file if you want to edit it per project:

```bash
cp /path/to/coding-agent-rules/AGENTS.md ./AGENTS.md
```

Use whichever filename your agent reads. If you need both, make one a symlink to the other.

To use the rules everywhere with Claude Code, link them as your global file instead:

```bash
ln -s /path/to/coding-agent-rules/AGENTS.md ~/.claude/CLAUDE.md
```

Install the skills into a project, or into `~/.claude/skills/` to have them in every project:

```bash
cp -r /path/to/coding-agent-rules/skills/* ./.claude/skills/
```

For project-specific rules, append to your copy, or keep the symlink and add a second rules file next to it.

## Contents

### `AGENTS.md`

The rules, grouped by topic:

- **Flow control**: defining success before starting, handing token-heavy work to subagents, and using a second model to review the result.
- **Communication**: lead with the outcome, put questions at the end, keep prose plain and free of LLM writing habits.
- **Reporting results**: say when tests fail or a step was skipped, don't call partial work done, and show the actual artifact when asked for proof.
- **Deciding vs. asking**: lay out the options on consequential choices, and ask before dropping or narrowing a requirement.
- **Code**: small incremental changes, no unrelated deletions, no placeholders, no fake data, no heuristics in place of the actual mechanism, no magic values, no changelog comments.
- **Running things**: check whether an app or service is already running before starting another copy.
- **Memory**: when to read the `_memory/` directory, and how it differs from the agent's built-in task tracking.
- **Command and prompt aliases**: short tokens for common instructions.

Every agreement has a name, so you can point to one when the agent breaks it: "NoSyntheticData", "you're doing NoLazyPatternMatching again", or `.rrr AskUserForStrategyChoices` to have the agent re-read it.

The aliases let you steer with very little typing: `.c` to continue, `.v` to verify, `.ts` to update task state, `.ip` to plan interactively, `.cn` to write a handoff. Some aliases point straight at a named agreement (`.pi` for ProveItToMe, `.nd` for ItsNotDoneUntilItCompletelyWorks), so the alias table also works as an index. Type `.?` to have the agent list them all.

### `skills/`

- **`memory-bank`**: the `_memory/` directory layout, how to set one up for a project, and how to keep it current. Includes the `currentTaskState.md` template.
- **`interactive-planning`**: the one-question-at-a-time spec interview behind `.ip`.
- **`handoff`**: the briefing behind `.cn`, for moving work into a fresh session. The agent writes it for whoever picks the work up next: what to read and in what order, the current state, the scope and where to stop, the standing constraints, and the definition of done.
- **`session-transcripts`**: searches and reads past Claude Code sessions stored under `~/.claude/projects/`, for questions like "what did we decide about X" or "find the session where I set up the migrations". Includes a Python script and a note on the transcript format.
- **`unslop`**: reviews or rewrites prose to remove LLM writing tells. Includes a snapshot of the [claudisms](https://github.com/joshwand/claudisms/tree/jw-additions) catalog (CC0), a pattern file for the DontSoundLikeALLM agreement, and a standard-library scanner that lists candidate phrases for the agent to judge.

## Structured memory

The memory bank adapts the [Cline Memory Bank](https://docs.cline.bot/improving-your-prompting-skills/cline-memory-bank). It records the project's purpose, scope, architecture, roadmap, and status. Think of it as:

1. The documentation and onboarding you'd give a new engineer on the project.
2. The backlog and roadmap a product manager would keep.
3. The status updates you'd give stakeholders.
4. Your working notes as you [yak](https://projects.csail.mit.edu/gsb/old-archive/gsb-archive/gsb2000-02-11.html)-[shave](https://youtu.be/AbSehcT19u0) your way through a feature or bug.

Memory goes in `_memory/`, laid out as the `memory-bank` skill describes. To set one up, ask the agent to create a memory bank. On an existing codebase it reads the repo, writes the basic facts from what it finds, and asks about what the code can't tell it.

Agents with their own automatic memory still benefit from this one when handing work between sessions, and for context you want to curate by hand.

## Workflow

### Starting a project

Run `.ip <the goal of the project>` to plan it interactively, then ask the agent to set up a memory bank from the result. On an existing codebase, let the agent read widely first.

### Day to day

1. `.m <your current goal>` to load memory and start work.
2. Build.
3. `.ts` to record task state before the context gets long, or `.cn` to write a handoff for a fresh session. `.mc` in the new session loads memory and continues.
4. `.um` when something the next session needs to know has changed.

## Related tools

[Repomix](https://repomix.com/) bundles a codebase, or part of one, into a single file you can drop into context. The `.m` alias uses it to load the memory bank in one call:

```bash
npx repomix --quiet --include _memory/ --ignore _memory/knowledgeBase --style markdown --stdout
```

## References

- [The new rules of context engineering for Claude 5 generation models](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models)
- [Prompting Claude Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5)
- [Cline Memory Bank](https://docs.cline.bot/improving-your-prompting-skills/cline-memory-bank)
- [Harper Reed: My LLM Codegen Workflow at ATM](https://harper.blog/2025/02/16/my-llm-codegen-workflow-atm/)
