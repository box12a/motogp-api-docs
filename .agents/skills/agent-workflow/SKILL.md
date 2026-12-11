---
name: agent-workflow
description: >-
  End-to-end workflow for working on motogp-api-docs tasks: startup journal review,
  simplified trunk-based branching from main, offline YAML/JSON/Python validation gates,
  modification journaling, Conventional Commits with Journal-Ref trailers, and safe
  --no-ff merge into main. Use at the start and end of every task.
---

# motogp-api-docs Agent Workflow

Follow this exact procedure for every task in **motogp-api-docs**.

## 1. Pre-Flight (Before Editing Anything)

1. Read [`.agents/journal/LATEST.md`](../../journal/LATEST.md) to inspect recent modifications and `Active Issues & Known Gotchas`.
2. Inspect Git state:
   ```bash
   git status
   git branch --show-current
   ```
3. Create a short-lived working branch from `main`:
   ```bash
   git checkout main
   git checkout -b <type>/<short-kebab-slug>
   ```
   Examples: `docs/v2-classifications-fields`, `feat/v2-entries-filters`, `fix/openapi-nullable-gap`, `chore/update-check-script`, `ci/drift-schedule`.

## 2. Implement & Verify

- Follow [`.agents/rules/docs-and-openapi.md`](../../rules/docs-and-openapi.md) (and activate `motogp-api-discovery` whenever probing live endpoints or investigating drift).
- Run all mandatory validation gates:
  ```bash
  python3 -m py_compile scripts/check_api.py
  python3 -c "import yaml; [yaml.safe_load(open(p)) for p in ['openapi/motogp-v1.yaml', 'openapi/motogp-v2.yaml']]"
  python3 -c "import json, glob; [json.load(open(p)) for p in glob.glob('examples/**/*.json', recursive=True)]"
  ```

## 3. Update the Modification Journal (Mandatory Before Commit)

1. Check the latest entry number in `.agents/journal/YYYY-MM.md` (create a new monthly file starting at `#001` when a new month begins).
2. Copy [`.agents/journal/TEMPLATE.md`](../../journal/TEMPLATE.md) and prepend the new entry (`YYYY-MM#NNN`) to `.agents/journal/YYYY-MM.md`.
3. Update `.agents/journal/LATEST.md` (prepend the new entry, keep at most 10 entries, update `Active Issues & Known Gotchas`).

## 4. Commit & Merge into `main`

1. Stage changes and commit with Conventional Commits + mandatory trailers (see [`.agents/rules/commits-and-git.md`](../../rules/commits-and-git.md)):
   ```bash
   git add <files>
   git commit -m "<type>(<scope>): <imperative summary in English>" \
     -m "<why this change was made>" \
     -m "Journal-Ref: YYYY-MM#NNN" \
     -m "Agent: <agent-name>"
   ```
2. Merge into `main` preserving task history and delete the local working branch:
   ```bash
   git checkout main
   git merge --no-ff <working-branch> -m "merge(main): integrate <working-branch>"
   git branch -d <working-branch>
   ```
3. **NEVER** run `git push`, `git push --force`, `git push --tags`, or `--no-verify` without explicit user permission.
