---
name: code-review-bugs
description: >-
  Use when user asks you to hunt a diff for bugs. Read-only.
disable-model-invocation: true
metadata:
  credits:
    skill: Bugbot (modeled on)
    author: Cursor
    url: "https://cursor.com/bugbot"
---

# Bugs

Hunt the diff for real bugs: code that does the wrong thing at runtime. Read-only. Do not edit files.

Spec fit, style, and naming belong to the other reviews. Skip them.

## Input

- The diff command and the commit list.
- Extra checks from the caller. They add to this review, never replace it.
- No diff → stop.

## Hunt

Read each changed hunk and the code around it: callers, callees, and the data it touches. Bugs often sit where the diff meets unchanged code.

Look for:

- **Logic**: wrong or inverted condition, off-by-one, wrong operator, unreachable branch.
- **Edge cases**: empty, null, zero, negative, huge, duplicate, missing key, unicode, timezone.
- **Errors**: swallowed exceptions, errors that lose data, missing cleanup, retries that repeat a side effect.
- **State and concurrency**: races, shared mutable state, non-idempotent jobs, stale caches, order assumptions.
- **Contracts**: a changed signature, return shape, or default that a caller outside the diff still relies on. Grep the callers.
- **Resources**: leaked connections, files, or locks; unbounded loops, queries, or memory.
- **Security**: injection, missing auth or validation at a trust boundary, secrets or personal data in logs.
- **Data**: migrations that lose or lock data, wrong units, float money.
- **Tests**: a test that cannot fail, or that asserts the bug.

Repo bug rules (`BUGBOT.md`, `.cursor/BUGBOT.md`, or a review section in `AGENTS.md`) add to this list.

## Bar

Report a bug only when you can name the input or state that triggers it and the wrong result, traced through the code. No "might be". Skip what tooling catches. No findings is a valid report.

## Report

Per finding, ordered by severity:

- **Severity:** high (data loss, security, crash on a common path), medium (wrong result on an edge case), or low.
- **Where:** file and line; quote the hunk.
- **Trigger:** the input or state.
- **Result:** what goes wrong.
- **Fix:** one line, at the root cause.

Under 400 words.
