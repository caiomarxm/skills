---
name: review
description: Reviews a diff independently for /review, /full-stop or /full-send. Standalone reviews are read-only.
metadata:
  credits:
    author: Theo Browne
    url: https://github.com/t3dotgg/tstack/tree/main/skills/sol-loop
---

# Review

## Engineering principles

- Solve today's problem at its source. Reuse existing mechanisms before adding
  another path. Look for code you can delete, including workarounds and wrappers.
- Inspect all callers; change only the ones in scope. A fix for two failing
  callers is not permission to change the default for everyone.
- Follow the repo's conventions. Use precise names, explicit types where useful,
  flat control flow and one clear owner for each decision.
- Prove behavior through the public interface. Keep tests the repo requires or
  that catch a realistic regression. A temporary reproduction can be enough.

## Independent review

For `/review` alone, report only. No edits, pushes or forge comments.
Identify the intended change and exclusions from the original request. Compare
the actual diff to the agreed base, including untracked work in scope.

Use the home repo's model tiers when available; name an allowed model on
each new subagent call, including QA. Use one independent reviewer by
default. For high risk, split the same round across
specialists in intent, regressions and maintainability. Give them the original
criteria, exclusions, diff location, check results and principles above.
Reviewers inspect surrounding code read-only and never delegate.

Ask: What breaks, what's missing, what changed outside scope, and what could
be simpler? For each finding cite the location, concrete consequence and
smallest fix. Separate blockers from suggestions. Skip speculative edge cases
and preferences without a concrete benefit.

When shipping, verify findings yourself. Fix real problems; push back with
evidence on scope creep. Recheck only changed code and open findings. Stop on
nits. **Three rounds total per change**, not per reviewer or push. If material
issues remain or the final behavior still needs review at the limit, stop and
bring Caio the evidence. The limit is not approval.
