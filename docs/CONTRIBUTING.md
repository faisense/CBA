# Contributing

How work is written, started and closed in CBA. Follow these steps for every issue, so the board and the issue history stay auditable.

## Where work lives

- **Issues** hold the work. Each issue is one deliverable that fits in one sprint.
- **Milestones** are sprints. Each runs one week, Wednesday to Tuesday, and states its demo and when it is done.
- **Board:** [Customer Behaviours Analytics](https://github.com/users/faisense/projects/1). Every issue is on it, with its Status and Work Type set.
- **Branches:** work goes into `dev`. `main` only gets releases.

### Status

| Status | Meaning | Set by |
|---|---|---|
| Backlog | Planned for a later sprint | Board automation, when the issue is added |
| Ready | In the current sprint, not started | You, at sprint planning |
| In progress | Someone is working on it | You, when you start |
| In review | Its pull request is open | You, when you open the PR |
| Done | The issue is closed | Board automation, when the issue closes |

### Work Type

| Work Type | Use for |
|---|---|
| Feature | Building or changing a DFD process or its config: pipeline, dashboard or metrics behavior |
| Research | A notebook experiment that ends in a recorded decision or number |
| Infra | Services, Docker Compose, CI, dependencies and test streams |
| Test | Accuracy or reliability tests against ground truth |
| Docs | Documentation and diagrams |
| Release | Demo, version tag and release notes |
| Bug | Something that worked is broken |

## Write an issue

On GitHub, **New issue** opens the **Task** template ([.github/ISSUE_TEMPLATE/task.md](../.github/ISSUE_TEMPLATE/task.md)), which has the body below. Blank issues are turned off. With the CLI, use `gh issue create --template Task`.

**Title:** start with the DFD process or store when the issue builds one, as in `2.0 Detect Objects: batch the newest frame of every camera`. Otherwise, use a short verb phrase, as in `Serve 3–4 test cameras`.

**Body:**

```markdown
**Objective:** Why this matters, in one sentence.

**Goal:** By <sprint due date>, <specific, measurable outcome>.

**Scope:** What to build or do.

**Done when**
- [ ] A check that passes or fails

**DFD:** <processes and stores it touches>

Part of **Sprint NN · Sprint name**.
```

The goal is SMART:

- **Specific:** one outcome, named exactly.
- **Measurable:** every Done-when check passes or fails. Where "works", "matches" or "a few seconds" would be vague, give a number, such as "within ±5%" or "within 10 s".
- **Achievable:** it fits in one sprint. If it doesn't, split it.
- **Relevant:** the objective says why it matters.
- **Time-bound:** the goal ends on the sprint's due date.

Leave out the **DFD** line if the issue touches no DFD process or store.

Then set the milestone, check that the issue is on the board, and set its **Work Type**.

## Start an issue

1. Pick the top card in **Ready** for the current sprint.
2. Assign yourself:
   ```sh
   gh issue edit <N> --add-assignee @me
   ```
3. Create a branch from `dev` that is linked to the issue:
   ```sh
   git switch dev && git pull
   gh issue develop <N> --base dev --checkout
   ```
   This creates a branch named `<N>-<title>` and lists it under the issue's **Development** section.
4. Move the card to **In progress**.

## While working

- Tick each **Done when** box on the issue as soon as it is met.
- If the scope or a target changes, edit the issue and add a comment saying what changed and why.
- Before opening a PR, check that `uv run ruff check` and `uv run pytest` pass.

## Close an issue

1. Open a pull request into `dev`:
   ```sh
   gh pr create --base dev --fill --body "Closes #<N>"
   ```
2. Move the card to **In review**.
3. Merge when CI is green and every Done-when box is ticked.
4. Close the issue and name the PR:
   ```sh
   gh issue close <N> --comment "Done in #<PR>"
   ```
   The board moves the card to **Done**. Moving the card to Done also works: the board then closes the issue.

### Dropped issues

Close with a reason, so the history shows the work wasn't done:

```sh
gh issue close <N> --reason "not planned" --comment "<why>"
```

### Why step 4 is manual

GitHub only acts on `Closes #<N>` when a PR merges into the default branch, which is `main`. PRs into `dev` neither close the issue nor link to it, so the issue has to be closed by hand.

## Release

At the end of a release, open a PR from `dev` into `main`, merge it, and tag the release on `main`.

## Audit rules

- Never delete an issue, and never use **Remove from project**. **Archive** closed cards instead: an archived card keeps its fields and can be restored from the board's **Archived items**.
- Close every issue with a reason, either completed or not planned with a comment.
- Don't close an issue with unticked Done-when boxes unless a comment explains why.
- Record changes to scope or targets in an issue comment, not only in an edit.
- One issue per branch and per PR.
