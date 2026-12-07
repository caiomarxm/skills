---
name: implement-pr-and-autopilot
description: >-
  Implement a PR or MR from a plan, spec, or chat task at one of three levels
  (quick, standard, critical): QA plan when the level needs one, implement,
  review, check, validate, commit, open it for review, and watch CI until it
  is ready.
---

# Implement PR and Autopilot

Flow: level → recon → QA plan → implement → review → check → validate → commit →
open the PR / MR → watch CI.

The work stays uncommitted until it is validated, then becomes one commit.
The QA plan is the plan. Do not plan with other skills.

## Levels

| | Quick | Standard | Critical |
|---|---|---|---|
| QA plan | none | Caio approves | Caio approves |
| Implement | standard tier | strong tier | strong tier |
| Review | depth scaled to what changed | full code-review | full code-review + cross-model review |
| Validate | repo checks + e2e sanity run | production-like env, e.g. a sandbox deploy | production-like env; Caio reviews the evidence before the MR opens |

Implement at medium effort on every level (critical: raise it if not enough).
Pick by risk: what breaks if this is wrong, and how hard it is to undo.

## You orchestrate

- Do not edit files, run tests, review diffs, or validate. Send a subagent.
  Yours: git (worktree, stage, commit, push), forge calls, and reading the
  exact files you need to name a root cause.
- Wait for a subagent's report before acting on its step.
- Tiers map to models in the home repo AGENTS.md. Implement uses the
  level's tier, review the standard tier, everything else the fast tier.
- One agent builds the whole change: every fix goes back to the implement
  subagent (resume it when the harness allows). Split only research.
- Subagents never ask Caio. They return questions and you ask Caio. An
  ambiguous or impossible spec point is a blocker, never a silent fallback.
- Claude Code subagents cannot start subagents: there, launch code-review's
  review subagents yourself.
- Repo has `.cursor/agents/` (`implementer`, `reviewer`, `validator`) → use
  them. Otherwise use general-purpose subagents.
- Caio flags a poor subagent decision → log it in the war room, if there is
  one.

Every subagent brief opens with:

```text
Restate the goal in one sentence, in your own words, before acting.
Read ~/checkr/projects/skills/skills/engineering/<skill>/SKILL.md and follow it.
Return a question instead of guessing.
Spec: <spec text>. Its decisions are settled.
Read the repo's AGENTS.md, CODING_STANDARDS.md and owning module docs first.
```

The steps below add lines to it.

## Input

The **source** is a spec, design doc, or plan file (prefer its `## Plan`
section; read `spec/<slug>` branches with `git show origin/spec/<slug>:<path>`),
or a task in the chat. No source → ask.

The source is the truth for scope and settled decisions. Build the whole
scope in one pass. A commit list in it is not an order of work.

**Which PR / MR** (sources with `### PR <N>` / `### MR <N>` headings): one →
that one; several and Caio named one → that one; otherwise ask which, and
nothing else.

**Spec text.** File → pass its path, plus `PR <N>` when there are headings.
Chat → subagents cannot see it: write the task, decisions, files, symbols
and constraints into one block and pass that block to every subagent.

**QA plan path:** `${TMPDIR:-/tmp}/qa-plans/<repo>-<branch>.md`, absolute.
**Recon path:** `${TMPDIR:-/tmp}/recon/<repo>-<branch>.md`, absolute.

First message: the source, the PR / MR, and the proposed level with a
one-line reason. Then start. Caio can override the level.

## Worktree

Work in a new git worktree under the home repo's `.worktrees/`, made as its
AGENTS.md says, cut from the freshly pulled default branch (never a spec
branch). Already in this task's worktree → stay. Name the branch like recent
ones, prefixed with the ticket key when there is one.

## Fix loop

Every step that finds a problem runs this:

1. Write one line: the root cause and the module that owns it. Owner is a
   different module → ask Caio.
2. Send the fix to the implement subagent.
3. Review (step 3), then check (step 4).
4. Behavior changed → re-run the check that proved the change, rewrite the
   PR / MR description from the final diff if one is open, and supersede
   outdated war-room decisions.
5. PR / MR already open → commit and push.

## 0. Recon (every level)

Launch one fast-tier exploration subagent, read-only, with the brief minus
its skill line, adding:

```text
Map the implementation surface into <recon path>:
- Code map: a table of `path:line | role`, one line each, repo-relative.
- Functions or modules to reuse or generalize instead of writing new code.
- Refactor candidates.
- Existing patterns to follow.
Do not edit files.
```

Quick: a short pass, but always run it.

## 1. QA plan (standard, critical)

Launch `qa-plan`, adding: `QA plan path: <path>. Recon: <recon path>.
Validate in a production-like environment.` plus how to validate, when named.

Show the plan to Caio per `plain-english`: what will be proven, how each
check runs, what is missing to run it, what cannot be proven. Link the file.
Ask: OK to start, or what to change? Wait.

- **OK** → step 2.
- **Changes** → relaunch with Caio's words, show it again.

## 2. Implement

Launch `feature-implement` on the level's tier, adding: `Build the whole
scope in one pass. Read <recon path>: reuse what it lists, or say in one
line why not.` and, when there is one, `The QA plan at <path> says how it
will be proven.`

## 3. Review

- **Quick:** scale depth to what changed. Docs or tests → one review
  subagent. Code or config → full code-review.
- **Standard, critical:** full code-review, every review it defines. A
  report missing one means it was skipped: relaunch.

Findings → fix loop.

**Critical, cross-model review.** After your own review is clean, pause and
give Caio:

- the worktree path
- the findings file: `${TMPDIR}/reviews/<repo>-<branch>.md`, resolved to an
  absolute path
- this prompt to paste in the other harness, on a different model:

```text
Read ~/checkr/projects/skills/skills/engineering/code-review/SKILL.md and follow it. Report only, no fixes.
Diff: branch <branch> against <default branch>, in <worktree path>.
Spec: <spec path, or the spec block>.
Write the findings to <findings file>.
```

When Caio says done, read the file. Real bugs → fix loop. Push back on the
rest in your report.

## 4. Check

Launch a check subagent:

```text
Find this repo's verification commands (AGENTS.md, Makefile, CI config) and
run every one that applies. Prefer Make targets. Do not edit files.
Report each command, pass or fail, with failing output.
```

Quick adds: `Unless an existing e2e test proves the change, run one quick
e2e sanity run of it. Verdict: works, does not work, or unproven.` Treat
that verdict as in step 5.

Red → fix loop. Never validate on a red tree.

## 5. Validate (standard, critical)

Launch `validate`, adding: `QA plan path: <path>. It is approved. Change:
the uncommitted diff in <worktree path>.`

- **works** → critical: show Caio the evidence and wait for OK. Then step 6.
- **does not work** → fix loop, then validate again. Still failing → stop
  and report.
- **unproven** (any level) → stop and ask Caio. MRs normally do not open
  with unproven gaps.

## 6. Commit

Commit the validated diff yourself as one commit: every changed and
untracked file that belongs to the change, no secrets. `git status` is clean
after.

## 7. Push and open the PR / MR

Forge from `git remote get-url origin`: GitLab → GitLab MCP; GitHub → `gh`.
No forge tool → push, stop, report the branch.

1. `git push -u origin <branch>`.
2. Title: mirror the two latest merged PRs / MRs: ticket key + short product
   title.
3. Description: a subagent follows `pr` on the full branch diff and the
   validate report. Its Why section reads `Why: chosen because X; rejected Y
   because Z; costs W.` No internal terms (QA plan, war-room ticket IDs), per
   `plain-english`.
4. Open it ready for review, not as a draft, against the default branch.

## 8. Watch CI

The harness watches PRs (e.g. Claude desktop Auto-fix) → leave it to that
watcher and do not poll. Otherwise poll CI and review threads about every 2
minutes until 10 minutes pass after the last push with nothing new.

- Failed job from this branch → fix loop.
- Flaky or infrastructure → retry once. Still failing → note it.
- Thread with a real bug → fix loop, then reply with the fixing SHA.
- Not a bug, or scope creep → push back with a short reason. Do not build it.
- Question → answer it.

## Report

PR / MR link and branch, commit, verdict, CI status, each review finding
and what happened to it, anything left open.
