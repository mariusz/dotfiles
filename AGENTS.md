# Starting work

Before starting work, creating a branch, or creating a git worktree in any repository, run `git fetch origin` and branch from the latest `origin/main` (or the repo's remote default branch) rather than a potentially stale local branch.

# Running commands

- Run long commands in the background and wait for the completion notification. If your tool has no notifications, make one blocking call with a timeout that covers the whole job. Never poll with `sleep`.
- Check that a path or git ref exists before you read it, unless you just saw it listed. Don't chain unrelated lookups into one command: a single miss marks the whole call as failed.
- After two failed pushes in a row, stop pushing. Run the failing test or check on its own, find the cause, then push again.

# Commits and pull requests

Before drafting a commit message, PR title, or PR description, run `humanizer` (`humanizer:humanizer` in Codex) in embedded mode.

For every PR you create or update, run `excellent-pr` by default to show user impact, before-and-after visuals when useful, and test evidence. Use `make-pr-easy-to-review` instead when reviewers need help navigating the diff, as with large refactors, generated files, noisy commit histories, or mixed mechanical and logic changes.

# Waiting on bb threads

- After you spawn a thread with `--parent-self`, finish your other work and end your turn. bb wakes you when the child finishes, fails or needs input, so don't poll it.
- Use `bb thread wait` only when the next step in this turn needs the result. Call it once with a timeout that covers the whole job, such as `--timeout 30m`, and keep waiting on that same command if your shell tool returns before it ends. Never loop over short timeouts: each one that expires is recorded as a failed command.

# Spawning DeepSeek agents

- Always spawn DeepSeek workers through `pi` (`deepseek/*`), never `acp-opencode` (`opencode-go/*`).
- Default to `deepseek/deepseek-flash` with `reasoningLevel: "low"` (or `"none"` for mechanical/shipping work). Reserve `deepseek/deepseek-v4-pro` (`high`) only for hard debugging or architecture/planning—it has no `low`/`medium` tier and defaults to `high`.
- Keep each DeepSeek worker scoped to one slice in a fresh thread rather than reusing long multi-turn threads that hit compaction.
