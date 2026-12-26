# Implementation Plan — <version>: <goal>

**Date:** <YYYY-MM-DD>
**Status:** <draft | approved | implemented | released>
**Base:** `<branch>` at `<commit>`; version <x.y.z>
**Source:** <bug report, request or issue>
**One sentence:** <what changes and why it matters>

## 0. In plain words

<The problem, then what this release does and does not do.>

## 1. Source review

<Include when a report or request has claims to check.>

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| <claim> | <verdict> | <action> |

## 2. Decisions to approve

1. **<Decision>.** <Reason and limits.>

## 3. Base state

Measured on <date>: test command `<command>`, result <passed / skipped / failed, with causes>.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | <defect> | `<file:line>` | <effect> |

**Already works and stays:** <list>

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W<n> — <name> (P<priority>)

**Files:** `<paths>`
**Change:** <what to do>
**Tests:** <cases and expected results>
**Done when:** <observable result>

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/<version>`, target branch `main`, baseline tag `pre-<version>`, release tag `v<version>`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/<version>` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: <list or none>.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-<version>` |
| C<n> <name> | <W items> | <tag or none> |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| <n> | <work> | <step or none> |

## 7. Out of scope

- **<Item>.** <Why, and when to revisit.>

## 8. Definition of done

- [ ] <one checkable result per workstream>
- [ ] Full suite is green and changed docs are reread.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] `release/<version>` merged into `main` and pushed; `main` and the release tag point at the release commit.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| <date> | <decision> | <status> |
