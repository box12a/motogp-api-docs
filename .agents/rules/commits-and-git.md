# Git Flow, Branching Strategy, and Commit Conventions

This document defines the mandatory Git workflow and commit message format for all agents and contributors working on **motogp-api-docs**.

---

## 1. Branching Model: Simplified Trunk-Based Flow

Because **motogp-api-docs** is a pure documentation and specification repository (no compiled release binaries), it uses a **simplified trunk-based workflow** with a single permanent branch (`main`) and short-lived task branches merged via `--no-ff`.

### Permanent Branch

| Branch | Purpose | Stability Guarantee | Agent Write Permission |
| :--- | :--- | :--- | :--- |
| `main` | Single permanent trunk holding verified docs, OpenAPI specs, synthetic examples, and `check_api.py` | Always passes YAML, JSON, and Python syntax checks | Merge completed short-lived branches via `--no-ff` only (never direct ad-hoc commits) |

### Short-Lived Working Branches

Every unit of work **must** start on a dedicated branch created from `main`:

| Prefix | Base Branch | Merge Target | Naming Pattern | Example |
| :--- | :--- | :--- | :--- | :--- |
| `docs/` | `main` | `main` | `docs/<short-kebab-slug>` | `docs/v2-classifications-params` |
| `feat/` | `main` | `main` | `feat/<scope>-<short-kebab-slug>` | `feat/v2-add-entries-endpoint` |
| `fix/` | `main` | `main` | `fix/<scope>-<short-kebab-slug>` | `fix/openapi-fractional-points` |
| `chore/` | `main` | `main` | `chore/<short-kebab-slug>` | `chore/agents-setup-and-ci` |
| `ci/` | `main` | `main` | `ci/<short-kebab-slug>` | `ci/weekly-drift-check` |

### Branch Lifecycle Rules for Agents

1. **Before starting work**:
   ```bash
   git status
   git checkout main
   git checkout -b docs/<short-kebab-slug>
   ```
2. **During work**:
   - Make small, atomic, validated commits on your working branch.
   - Update `.agents/journal/YYYY-MM.md` and `.agents/journal/LATEST.md` before every commit.
3. **Finishing a task**:
   - Ensure all validation gates pass (Python `py_compile`, OpenAPI YAML parse, JSON examples parse).
   - Switch to `main`, merge with `--no-ff` to preserve task history and allow easy single-commit revert, and delete the local working branch:
     ```bash
     git checkout main
     git merge --no-ff docs/<short-kebab-slug> -m "merge(main): integrate docs/<short-kebab-slug>"
     git branch -d docs/<short-kebab-slug>
     ```
4. **Remote Operations (Human-Gated Only)**:
   - **NEVER** execute `git push`, `git push --force`, `git push --tags`, or `git reset --hard` on shared/remote refs unless explicitly instructed by the user.
   - **NEVER** bypass hooks with `--no-verify`.

---

## 2. Commit Message Specification

Every commit **must** follow **Conventional Commits** with a mandatory scope and traceability trailers:

```text
<type>(<scope>): <imperative summary in English, max 72 chars>

<optional body explaining WHY the change was made or what API drift
 was observed live. Wrap at 72 chars.>

Journal-Ref: YYYY-MM#NNN
Agent: <agent-identifier>
```

### Header Rules
- **Language**: English only.
- **Mood**: Present imperative tense (`add`, `fix`, `document`, `update`, `deprecate` — never `added`, `fixes`, `updating`).
- **Capitalization & punctuation**: Start summary with lowercase; **no trailing period**.
- **Length**: Keep the first line at **<= 72 characters**.

### Allowed Types

| Type | When to Use |
| :--- | :--- |
| `docs` | Markdown documentation updates (`README.md`, `docs/`) |
| `feat` | Documenting a newly discovered endpoint, parameter, OpenAPI schema, or `check_api.py` capability |
| `fix` | Correcting an inaccurate schema, parameter type, status code, or script bug |
| `refactor` | Restructuring docs, OpenAPI components, or `scripts/check_api.py` without semantic change |
| `chore` | Agent rules/skills, journal maintenance, license or repo housekeeping |
| `ci` | GitHub Actions workflow configuration (`.github/workflows/`) |
| `style` | Formatting-only changes (YAML/JSON/Markdown spacing) |

### Allowed Scopes

| Scope | Target Area |
| :--- | :--- |
| `v2` | `/motogp/v2/...` documentation, OpenAPI paths, and examples |
| `v1` | `/motogp/v1/...` documentation, OpenAPI paths, and examples |
| `openapi` | `openapi/motogp-v1.yaml` and `openapi/motogp-v2.yaml` |
| `examples` | Synthetic JSON examples under `examples/` |
| `scripts` | `scripts/check_api.py` |
| `docs` | Cross-cutting `README.md`, `docs/migration-v1-to-v2.md`, `docs/quirks-and-gotchas.md` |
| `agents` | `AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.agents/` |
| `ci` | `.github/workflows/` |

### Mandatory Trailers
- `Journal-Ref: YYYY-MM#NNN` — Links the commit directly to the matching entry in `.agents/journal/YYYY-MM.md`.
- `Agent: <agent-identifier>` — Identifies the agent/tool that produced the commit (e.g., `Antigravity`, `Claude Code`, `Cursor`).

---

## 3. Examples

### Good Commit
```text
feat(v2): document event query parameter on world-standings

Verify live that GET /motogp/v2/results/world-standings accepts an
optional event UUID returning historical standings as of that round.
Update docs/v2-endpoints.md and openapi/motogp-v2.yaml accordingly.

Journal-Ref: 2026-12#002
Agent: Antigravity
```

### Bad Commits (Do NOT Do This)
- `update docs` — Missing type, missing scope, vague summary, missing trailers.
- `docs: Updated OpenAPI.` — Missing scope, past tense, capitalized, trailing period, missing trailers.
