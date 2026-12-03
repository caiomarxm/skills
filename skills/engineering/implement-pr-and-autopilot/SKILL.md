---
name: implement-pr-and-autopilot
description: >-
  Implement a PR or MR from a plan, spec, or chat task. Write a QA plan, get
  the user's OK, implement, review, check, validate, commit, open it for
  review, and watch CI and Bugbot until merge-ready.
---

# Implement PR and Autopilot

The flow: QA plan → user OK → implement → review → check → validate →
commit → open the PR / MR → watch CI and Bugbot.

The work stays uncommitted until it is validated. Then it is one commit.

Do not plan with `feature-plan` or `grilling`. The QA plan is the plan.

## You orchestrate. You do not do.

- Do not read code, edit files, run tests, review diffs, or validate
  yourself. Send a subagent. Git housekeeping (pull, branch, stage, commit,
  push) and forge polling are yours.
- Hold the source, the QA plan path, and the subagent reports. Decide each
  next step from the reports.
- Never act on a step before the subagent you are waiting on returns.
- **Subagent models:** qa-plan and validate use Composer 2.5, or Grok 4.7
  High when validation is very hard. Implement, check, and open PR use
  Composer 2.5. Review uses Grok 4.7 High for independent review.
- **Subagent selection:** if the target repo defines custom agents in
  `.cursor/agents/` (`implementer`, `reviewer`, `validator`), use them.
  Otherwise launch `generalPurpose` subagents pointing to the repo's
  `AGENTS.md`, `CODING_STANDARDS.md`, and layer docs, plus the skill below.

Every subagent prompt starts with the skill to follow, by absolute path.
The skills live in `~/checkr/projects/skills/skills/engineering/`:

```text
Read ~/checkr/projects/skills/skills/engineering/<skill>/SKILL.md and follow it.
```

## Input

The **source** is one of:

- A spec, a design doc, or a plan file. A plan may have a `## Plan` section
  (preferred). If specs live on a `spec/<slug>` branch, read them with
  `git fetch origin spec/<slug>` and `git show origin/spec/<slug>:<path>`.
- A task described in the chat.

No source → stop and ask.

The source is the truth for scope, tests, and settled decisions. Follow
settled decisions without relitigating them. The whole scope is built in
one pass. A commit list in the source is not an order of work.

**Which PR / MR** (only for sources with `### PR <N>` or `### MR <N>`
headings):

- One heading → that PR / MR.
- Several, and the user named one → that one.
- Several, and the user named none → ask which. Ask nothing else.

State your reading (source, PR / MR) in your first message, then start.

**Spec text.** Every subagent needs the spec.

- Source is a file → pass `@<source-file>` or
  `origin/spec/<slug>:<path>`, plus `PR <N>` / `MR <N>` when there are
  headings.
- Source is the chat → subagents cannot see this chat. Write the task, the
  decisions already made, and the files, symbols, and constraints into one
  block. Pass that same block to every subagent.

**QA plan path.** `${TMPDIR:-/tmp}/qa-plans/<repo>-<branch>.md`, resolved to
an absolute path. Outside the repo, so it never lands in the diff.

## Branch

Work in the current workspace (no worktree unless asked). Before you start:

- On a feature branch for this task → stay on it.
- On the default branch (`main` / `master`) → pull, then cut a feature
  branch from it (never from a spec branch). Match recent branch naming in
  `git log --oneline`, prefixing the ticket key when present (e.g.
  `EDATA-1790/xpath-consistency`). Cloud agents use their required branch
  prefix.

Never commit to the default branch.

## 1. QA plan

Launch the `qa-plan` subagent:

```text
Read ~/checkr/projects/skills/skills/engineering/qa-plan/SKILL.md and follow it.

Spec: <spec text>.
QA plan path: <path>.
<How to validate, when the spec or the user names it.>
```

Then show the plan to the user, written the way the `plain-english` skill
says: what will be proven, how each check runs, what is missing to run it,
and what cannot be proven. Link the plan file. End with one ask: OK to
start, or what to change?

This is the only stop. Wait for the answer.

- **OK** → step 2. From here on, do not ask the user anything.
- **Changes** → relaunch the plan subagent with the user's words added,
  then show it again.

## 2. Implement

Launch the `feature-implement` subagent (or `implementer` if present):

```text
Read ~/checkr/projects/skills/skills/engineering/feature-implement/SKILL.md and follow it.

Spec: <spec text>. Build the whole scope in one pass.
Decisions in the spec are settled. Do not relitigate them.
Read the repo's AGENTS.md and owning layer or module docs before editing.
The QA plan at <path> says how the work will be proven.
```

## 3. Review

Launch the `code-review` subagent (or `reviewer` if present, using Grok 4.7
High). It must run both axes, Standards and Spec, in parallel sub-agents,
then fix. A lighter review does not count.

```text
Read ~/checkr/projects/skills/skills/engineering/code-review/SKILL.md and follow it
through step 6: review, then fix.

The diff is uncommitted, in <workspace path>.
Fixed point: HEAD.

Spec: <spec text>.
Decisions in the spec are settled. Do not relitigate them.
Read the repo's CODING_STANDARDS.md and AGENTS.md before reviewing.
```

The report must have `## Standards` and `## Spec`. Missing either means the
review was skipped. Relaunch it with the same prompt.

## 4. Check the tree

Launch a check subagent:

```text
Discover this repo's verification commands from AGENTS.md, Makefile, and CI
config (lint, typecheck, unit, integration, e2e). Run all applicable checks.
Prefer the repo's Make targets. Do not edit files.
Report each command, pass or fail, and the failing output.
```

Then run Bugbot on the uncommitted diff.

Red suites or Bugbot bugs → send them to `feature-implement` as findings,
then review again (step 3) and check again. Never validate on a red tree.

## 5. Validate

Launch the `validate` subagent (or `validator` if present, using Grok 4.7
High for hard validations):

```text
Read ~/checkr/projects/skills/skills/engineering/validate/SKILL.md and follow it.

Spec: <spec text>.
QA plan path: <path>. It is approved.
Change: the uncommitted diff in <workspace path>.
```

- **works** → step 6.
- **does not work** → send the failing checks and their evidence to
  `feature-implement` as findings, review again (step 3), check the tree
  (step 4), then validate again. Still failing → stop and report to the user.
- **unproven** → step 6, and list the gaps in the PR / MR description.

## 6. Commit

Commit the validated diff yourself, as one commit. Stage every changed and
untracked file that belongs to the change, then commit. Do not run
`commit-story`. Do not split the history.

- Match the repo's recent commit message style. When the repo uses gitmoji,
  write `:gitmoji: brief value` (max 50 chars, literal `:emoji:`, no file
  names or ticket IDs).
- Never commit to the default branch.
- Never commit secrets.
- Verify `git status` is clean after the commit.

## 7. Push and open PR / MR

Do not open a PR / MR on a red tree.

Detect the forge from `git remote get-url origin`:

- **GitLab** → use GitLab MCP (`plugin-checkr-gitlab-gitlab`) for all reads,
  MR creation and updates, pipelines, discussions, and replies (cloud
  agents use their built-in PR tool).
- **GitHub** → use `gh` CLI (`gh pr create --base <default branch>`).
- No forge tool available → push, stop, and report the branch to the user.

Steps:

1. Push: `git push -u origin <branch>`.
2. Title: mirror the two most recent merged PRs / MRs on the repo. Use the
   ticket key (when there is one) + a short product title.
3. Description: launch a subagent that reads
   `~/checkr/projects/skills/skills/engineering/pr/SKILL.md` and follows it,
   on the full branch diff and the validate report. Include any `unproven`
   result or spec gaps. Follow any repo attribution convention.
4. Open it ready for review, **not as a draft**, targeting the default
   branch. Bugbot does not comment on drafts. No `Draft:` or `WIP:` title
   prefix.

## 8. Bugbot and CI watch

Poll CI and review threads (Bugbot and humans) about every **2 minutes** for
**at least 10 minutes** after the last push. Every new push restarts the
10-minute clock.

- **Bugbot check:** if Bugbot has not reviewed 10 minutes after push, post a
  bare `bugbot run` comment (no attribution line) and wait one more cycle.
  Still silent → note it in the final report and continue.
- **CI pipeline (latest commit):** inspect logs for any failed job.
  - Caused by this branch → `feature-implement` → review → check → commit →
    push.
  - Flaky or infrastructure → retry once. Still failing → note in the final
    report.
- **Threads and comments (Bugbot or human):**
  - **Real bug** → fix it (`feature-implement` → review → check → commit →
    push). Re-run validate if behavior changed. Reply with the fixing commit
    SHA, and resolve Bugbot threads. Leave human threads for the author to
    resolve.
  - **Not a bug or scope creep** → push back in the thread with a concise
    reason **without implementing it**.
  - **Question** → answer directly in the thread.

**Completion criterion:** latest pipeline is green and 10 minutes have
elapsed since the last push with no unresolved actionable comments.

## Stop merge-ready

**Hard guardrail:** NEVER merge and NEVER enable auto-merge. The user merges.

Report to the user:

- PR / MR link and branch
- Commit
- Validate verdict (`works` / `unproven` + gaps)
- CI status, Bugbot and review findings, and the disposition of each
- Anything left open
