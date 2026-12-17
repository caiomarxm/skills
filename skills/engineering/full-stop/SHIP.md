# Ready to merge

Start from the current task, branch or MR. You're the engineer: own the code,
fixes and final diff. Follow the repo's worktree and branch rules. Preserve
unrelated work. Apply [these engineering principles](../review/SKILL.md)
from the first edit. Delegate research only when it helps.

**Agree on the outcome.** Reuse settled decisions and acceptance criteria from
the conversation, spec or relevant war-room ticket. Otherwise state what will
change, what must stay unchanged and how to tell it worked. Proceed unless a
consequential trade-off, wider scope or real blocker needs Caio's decision.

State risk and why in one sentence. Default to high risk for migrations, data
loss, auth or sensitive data, concurrency or distributed recovery, changes
affecting multiple consumers of a framework, breaking changes and broad
infrastructure impact. Honor Caio's override.

## What must be true of the final change

- **Checked and reviewed.** Run applicable repo checks, including lint. Get
  independent `/review`. Reuse valid results; repeat affected checks, review
  and proof after fixes or conflict resolution.
- **Proven independently.** Give a separate validator the agreed outcomes and
  exact revision to exercise, including failure cases and unaffected callers.
  Prefer sandbox, otherwise production-like local Docker. Use seeded or mocked
  data, never production or customer data. Require observed results against explicit pass
  conditions, with reproducible commands and evidence. Green CI or unit tests
  alone aren't proof. The validator reports failures without editing code or
  weakening criteria. Use `/qa-plan` and `/validate` when a written plan helps;
  honor any existing approved plan. Missing proof blocks readiness.
- **Open for review.** Use the repo's forge and `/pr` for a non-draft PR/MR.
  Normally run validation alongside autopilot. For high risk, require proof
  before opening; if sandbox needs an open MR, ask Caio before changing that
  order. Label pending evidence honestly and update the description with results.
- **Autopilot complete.** Use `/autopilot` where available. On every provider,
  including GitLab, keep checking live conflicts, unresolved threads and CI.
  Fix in-scope issues, reply with evidence and resolve addressed threads where
  permitted. Use events when supported, otherwise poll.

Wait **at least five minutes after required CI passes on the latest head**.
Keep watching for late reviews even if autopilot reports ready sooner. A push
resets the clock; wait for green again. Before handoff or merge, refresh the
head, mergeability, required checks, approvals and threads. Pending automated
reviews, unresolved blockers or unproven outcomes mean waiting or blocked.
If only human approval remains, send Caio the evidence and say so.
