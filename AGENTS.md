# motogp-api-docs — Master Agent Governance & Engineering Instructions

> **Single Source of Truth**: This file and the `.agents/` directory define the mandatory rules, legal guardrails, OpenAPI standards, and Git workflow for every AI agent and contributor working on **motogp-api-docs**.

## 1. Repository Identity

**motogp-api-docs** is an independent, unofficial, community-maintained documentation project for the public read-only JSON endpoints of the MotoGP Pulselive API (`https://api.motogp.pulselive.com/`), covering both **`v1`** and **`v2`**:

- **OpenAPI 3.1.0 specifications**: `openapi/motogp-v2.yaml` and `openapi/motogp-v1.yaml`
- **Human-readable Markdown guides**: `docs/v2-endpoints.md`, `docs/v1-endpoints.md`, `docs/migration-v1-to-v2.md`, `docs/quirks-and-gotchas.md`
- **Anonymized, schema-faithful JSON examples**: `examples/v2/` and `examples/v1/`
- **Polite zero-dependency drift-check tool**: `scripts/check_api.py` (Python 3 stdlib only)
- **License**: Dual-licensed `MIT OR Apache-2.0`.

---

## 2. Non-Negotiable Rules (Always Active)

1. **Read the Journal First**: Before making any edits or investigating API drift, read [`.agents/journal/LATEST.md`](.agents/journal/LATEST.md) to understand recent changes, active deprecations, and known gotchas.
2. **Language Policy**:
   - Write **all** documentation, OpenAPI descriptions, scripts, comments, commit messages, agent rules, and journal entries in **English**.
3. **Legal & Ethical Guardrails**:
   - **Public Read-Only `GET` Only**: Never document, probe, or attempt to bypass authenticated, paywalled, DRM-protected, or non-public endpoints.
   - **No Proprietary Code or Media**: Never copy frontend JavaScript source code, official logos, images, PDFs, or rider biographies into this repository.
   - **Anonymized Synthetic Examples Only**: Keep `examples/**/*.json` compact and synthetic/anonymized while preserving 100% accurate field names, data types, nullables, and upstream quirks.
   - **Polite Probing Only**: Throttle live `GET` requests (`>= 250ms` delay), send a clean `User-Agent`, stop immediately on HTTP `429` or any anti-bot challenge, and never brute-force or fuzz endpoints.
4. **Simplified Trunk-Based Git Workflow & Remote Protection** (details: [`.agents/rules/commits-and-git.md`](.agents/rules/commits-and-git.md)):
   - `main` is the **single permanent branch** (no `develop` branch — this is a pure documentation repository).
   - Start every task from `main` on a short-lived working branch: `docs/<slug>`, `feat/<scope>-<slug>`, `fix/<scope>-<slug>`, `chore/<slug>`, or `ci/<slug>`.
   - Once all validation gates pass and the journal is updated, merge your completed task branch into `main` using `git merge --no-ff <branch>` and delete the local working branch (`git branch -d <branch>`).
   - **NEVER** commit directly to `main` without a short-lived task branch (keeps history atomic and easily revertible).
   - **NEVER** run `git push`, `git push --force`, `git push --tags`, `git reset --hard`, or `--no-verify` without explicit user confirmation.
5. **Commit Format (Conventional Commits + Traceability)**:
   - Every commit **must** follow:
     ```text
     <type>(<scope>): <imperative summary in English, <= 72 chars>

     <optional body explaining WHY>

     Journal-Ref: YYYY-MM#NNN
     Agent: <agent-identifier>
     ```
   - Allowed types: `docs`, `feat`, `fix`, `refactor`, `chore`, `ci`, `style`.
   - Allowed scopes: `v1`, `v2`, `openapi`, `examples`, `scripts`, `docs`, `agents`, `ci`.
6. **Mandatory Modification Journal** (details: [`.agents/rules/journal-protocol.md`](.agents/rules/journal-protocol.md)):
   - Before every commit, prepend a structured entry (`YYYY-MM#NNN`) to `.agents/journal/YYYY-MM.md` and update `.agents/journal/LATEST.md`.
   - Include files changed, rationale, exact verification commands/results, and any known follow-ups or newly observed API drift.
7. **Documentation Synchronization & Quality Gates** (details: [`.agents/rules/docs-and-openapi.md`](.agents/rules/docs-and-openapi.md)):
   - Never document an endpoint or parameter without verifying its live HTTP behavior (or explicitly marking it unverified).
   - Keep `openapi/`, `docs/`, `examples/`, and `scripts/check_api.py` synchronized whenever an endpoint is added, updated, or deprecated (`410 Gone`).
   - Before every commit, all three validation commands must pass with zero errors:
     ```bash
     python3 -m py_compile scripts/check_api.py
     python3 -c "import yaml; [yaml.safe_load(open(p)) for p in ['openapi/motogp-v1.yaml', 'openapi/motogp-v2.yaml']]"
     python3 -c "import json, glob; [json.load(open(p)) for p in glob.glob('examples/**/*.json', recursive=True)]"
     ```

---

## 3. Repository Knowledge Index

Read these files on demand based on your current task:

| Category | File | Purpose |
| :--- | :--- | :--- |
| **Git & Commits** | [`.agents/rules/commits-and-git.md`](.agents/rules/commits-and-git.md) | Simplified trunk-based Git Flow (`main` + short-lived branches), Conventional Commits + trailers |
| **Journal Protocol** | [`.agents/rules/journal-protocol.md`](.agents/rules/journal-protocol.md) | How to log changes and track API drift across agent sessions |
| **Docs & OpenAPI Rules** | [`.agents/rules/docs-and-openapi.md`](.agents/rules/docs-and-openapi.md) | OpenAPI 3.1.0 conventions, synthetic examples, sync rules, legal checklist |
| **v2 Reference** | [`docs/v2-endpoints.md`](docs/v2-endpoints.md) | Verified `/motogp/v2/...` endpoints and schemas |
| **v1 Reference** | [`docs/v1-endpoints.md`](docs/v1-endpoints.md) | Verified `/motogp/v1/...` endpoints (Results, Broadcast, Timing, Sportsdata) |
| **Migration Guide** | [`docs/migration-v1-to-v2.md`](docs/migration-v1-to-v2.md) | Side-by-side `v1 → v2` migration & breaking changes |
| **Quirks Catalog** | [`docs/quirks-and-gotchas.md`](docs/quirks-and-gotchas.md) | Upstream bugs, typos, UUID bridges, and defensive parsing rules |
| **Latest Journal** | [`.agents/journal/LATEST.md`](.agents/journal/LATEST.md) | Last 10 agent entries & active API drift notes (always read at session start) |
| **Journal Template** | [`.agents/journal/TEMPLATE.md`](.agents/journal/TEMPLATE.md) | Copy-paste schema for new journal entries |

---

## 4. Specialized Skills (`.agents/skills/`)

Activate the relevant skill before executing its corresponding workflow:

- `agent-workflow` ([`.agents/skills/agent-workflow/SKILL.md`](.agents/skills/agent-workflow/SKILL.md)): End-to-end session startup, branching from `main`, validation, journaling, commit, and `--no-ff` merge into `main`.
- `motogp-api-discovery` ([`.agents/skills/motogp-api-discovery/SKILL.md`](.agents/skills/motogp-api-discovery/SKILL.md)): Polite probing, drift investigation, OpenAPI 3.1 + Markdown + synthetic example + `check_api.py` synchronization.
