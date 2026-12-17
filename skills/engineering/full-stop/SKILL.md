---
name: full-stop
description: Takes a task, branch or existing PR/MR to merge-ready and leaves it open for you.
disable-model-invocation: true
metadata:
  credits:
    author: Theo Browne
    url: https://github.com/t3dotgg/tstack/tree/main/skills/full-stop
---

# Full Stop

Own the change until it meets [the shipping criteria](SHIP.md). Leave it open
for Caio. Never merge, enable auto-merge, enqueue a merge or delegate those
actions. Check before working on an existing MR, pushing or handing off. If
auto-merge is on or the MR is queued, stop and alert Caio. Resume only after
the forge confirms both are off.

Hand off the link, verified commit, QA evidence, CI and review status, and
anything Caio needs to know before merging. Say explicitly that it is unmerged.
