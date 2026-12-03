---
name: implement-pr-and-autopilot
description: >-
  Implement a PR or MR commit by commit from a plan, spec, or chat task,
  validate it, open a draft, and watch CI and Bugbot until merge-ready.
disable-model-invocation: true
---

# Implement PR and Autopilot

Ship one PR or MR end to end without user interaction once started. Do not
plan: no `feature-plan`, no `grilling`.

## You orchestrate. You do not do.

- Delegate code reading, edits, tests, reviews, local checks, and validation
  to subagents. Keep git housekeeping (pull, branch, stage, commit, push)
  and forge polling in the main thread.
- Hold the source, commit plan, and subagent reports; decide each next step
  from the reports. Never act before the awaited subagent returns.
- **Subagent models:** default to Composer 2.5; use Grok 4.7 High for
  independent reviews and hard validations.
- **Subagent selection:** if the target repo defines custom agents in
  `.cursor/agents/` (`module-tester`, `implementer`, `reviewer`,
  `validator`), use them. Otherwise launch `generalPurpose` subagents
  pointing to the repo's `AGENTS.md`, `CODING_STANDARDS.md`, layer docs, and
  the matching workspace engineering skill in `.cursor/skills/`.

## Input

The **source** is one of:

- A commit-by-commit plan: a spec with a `## Plan` section (preferred). If
  specs live on a `spec/<slug>` branch, read them with
  `git fetch origin spec/<slug>` and `git show origin/spec/<slug>:<path>`.
- A spec or design doc file.
- A task described in the chat.

No source → stop and ask.

The source is the truth for scope, tests, and settled decisions. Follow
settled decisions without relitigating them.

**Commits:**

- Plan has a commit list → run one loop per commit, in order.
- No commit list → treat the whole task as one commit.

**Which PR / MR** (only for sources with `### PR <N>` or `### MR <N>`):

- One heading → that PR/MR.
- Several, and the user named one → that one.
- Several, and the user named none → ask which. Ask nothing else.

State your reading (source, PR/MR, commits) in your first message, then
start.

**Context for subagents:**

- File or spec-branch source → pass `@<source-file>` or
  `origin/spec/<slug>:<path>`, plus `, under ### PR/MR <N>` when split.
- Chat source → subagents cannot see this chat. Pack the task, settled
  decisions, files, symbols, and constraints into one reusable block and
  pass it to every subagent.

## Branch

Work in the current workspace (no worktree unless asked). Before commit 1:

- On a feature branch for this task → stay on it.
- On the default branch (`main` / `master`) → pull, then cut a feature
  branch from it (never from a spec branch). Match recent branch naming in
  `git log --oneline`, prefixing the ticket key when present (e.g.
  `EDATA-1790/xpath-consistency`). Cloud agents use their required branch
  prefix.

Never commit to the default branch.

## Per-commit loop

Run steps 1–4 for each commit `K` in order.

### 1. Test first

Launch the test subagent (`module-tester` if present, else `generalPurpose`):

```text
Spec: <spec>. Commit <K> of its ## Plan<PR/MR line>.
Read the repo's AGENTS.md and testing standards first.
Write failing tests for commit <K> only, targeting the spec's test seams
and public interfaces. Follow settled decisions in the spec.
```

- Tests written → stage them (`git add <files>`) so any later edits appear
  in `git diff -- <files>` (staging is not a commit). Keep the report for
  steps 2 and 3.
- "No tests for this commit" → continue to step 2 and state that in its
  prompt.
- Blocked on an unfillable test-kit gap → stop and report to the user.

### 2. Implement

Launch the implementer subagent (`implementer` if present, else
`generalPurpose` reading `.cursor/skills/feature-implement/SKILL.md`):

```text
Task: <spec>, commit <K> of its ## Plan<PR/MR line>.
Implement commit <K> only. Follow settled decisions in the spec.
Read the repo's AGENTS.md and owning layer/module docs before editing.

Make these tests pass without weakening them:
<test files and failing test names/reasons, or "none">
Spec gaps reported by tester: <gaps, or "none">.
```

Single-commit task → omit the `commit <K>` phrasing.

### 3. Independent review

Launch an independent reviewer (`reviewer` if present, else `generalPurpose`
reading `.cursor/skills/code-review/SKILL.md`, using Grok 4.7 High):

```text
Fixed point: HEAD. Review the uncommitted diff in <workspace path>.
Read the repo's CODING_STANDARDS.md, AGENTS.md, and relevant layer
standards before reviewing. Apply fixes directly when clear.

Spec: <spec>, commit <K> (only commit <K> is in scope; later commits are
not missing work). Follow settled decisions in the spec.
Tester-written test files: <files>. Inspect `git diff -- <files>` and
verify every test edit has a stated reason.
```

After review, re-run the commit's test files via a subagent. If any test is
still red → send failures to Implement → Review → re-run. Still red after
retry → stop and report to the user.

### 4. Commit

Stage every changed and untracked file belonging to this commit (`git add`),
then commit. Verify `git status` is clean before starting the next commit.

- Commit message: `:gitmoji: brief value` (max 50 chars, literal `:emoji:`,
  no file names or ticket IDs). Use the plan's commit title when it fits.
- If any tester test was modified, list each stated reason in the commit
  body.
- Never commit secrets.

## After the last commit

### 1. Full local verification

Launch a verification subagent (`generalPurpose`):

```text
Discover this repo's verification commands from AGENTS.md, Makefile, and CI
config (lint, typecheck, unit, integration, e2e). Run all applicable checks
without editing files. Report each command, exit status, and failing output.
```

Any red check → send failures to Implement → Review → Commit, then
re-verify. **Completion criterion:** every applicable local check is green.
Never open a PR/MR on a red tree.

### 2. Independent validation

Launch an independent validator (`validator` if present, else
`generalPurpose` reading `.cursor/skills/validate/SKILL.md`):

```text
Spec: <spec>. Prove the desired outcome works as close to production as
possible (real entrypoints, local containers, or integration boundary).
Change: commits since <default branch>.
<Explicit validation instructions from spec or user, if any.>
Return raw evidence and a verdict: WORKS, DOESN'T WORK, or unproven.
```

- **WORKS** → proceed to Push & open draft.
- **DOESN'T WORK** → send failing outcomes and evidence to Implement →
  Review → Commit → re-verify → Validate again. Still failing → stop and
  report to the user.
- **unproven** → proceed to Push & open draft, and record every gap in the
  description.

## Push and open Draft PR / MR

Detect the forge from `git remote get-url origin`:

- **GitLab** → use GitLab MCP (`plugin-checkr-gitlab-gitlab`) for all reads,
  MR creation/updates, pipelines, discussions, and replies (cloud agents use
  their built-in PR tool).
- **GitHub** → use `gh` CLI (`gh pr create --draft --base <default branch>`).
- No forge tool available → push, stop, and report the branch to the user.

Steps:

1. Push: `git push -u origin <branch>`.
2. Title: mirror the two most recent merged PRs/MRs on the repo — ticket key
   (when present) + short product title.
3. Description: launch a subagent using the repo's
   `.cursor/skills/mr-description/SKILL.md` if present, else
   `.cursor/skills/pr/SKILL.md`, on the full branch diff and validation
   evidence. Include any `unproven` or spec gaps. Follow any repo
   attribution convention.
4. Open as a **Draft** targeting the default branch.

## Bugbot and CI watch

Poll CI and review threads (Bugbot and humans) about every **2 minutes** for
**at least 10 minutes** after the last push. Every new push restarts the
10-minute clock.

- **Bugbot check:** if Bugbot has not reviewed 10 minutes after push, post a
  bare `bugbot run` comment (no attribution line) and wait one more cycle.
  Still silent → note it in the final report and continue.
- **CI pipeline (latest commit):** inspect logs for any failed job.
  - Caused by this branch → Implement → Review → Commit → Push.
  - Flaky or infrastructure → retry once; still failing → note in final
    report.
- **Threads and comments (Bugbot or human):**
  - **Real bug** → Implement → Review → Commit → Push (re-run Validator if
    behavior changed), reply with the fixing commit SHA, and resolve Bugbot
    threads. Leave human threads for the author to resolve.
  - **Not a bug or scope creep** → push back in the thread with a concise
    reason **without implementing it**.
  - **Question** → answer directly in the thread.

**Completion criterion:** latest pipeline is green and 10 minutes have
elapsed since the last push with no unresolved actionable comments.

## Stop merge-ready

**Hard guardrail:** NEVER merge, NEVER enable auto-merge, and NEVER mark the
Draft ready.

Report to the user:

- PR / MR link and branch
- Commits
- Validator verdict (`WORKS` / `unproven` + gaps)
- CI status, Bugbot/review findings, and disposition of each
- Anything left open
