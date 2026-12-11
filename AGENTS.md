# motogp-api-docs — Agent Governance & Maintenance Rules

> Lightweight engineering and compliance rules for maintaining the unofficial **MotoGP Pulselive API (`v1` & `v2`)** documentation repository.

## 1. Repository Purpose

This repository documents the public, unauthenticated read-only JSON interfaces of `https://api.motogp.pulselive.com/` using:
- **OpenAPI 3.1.0 specifications** (`openapi/motogp-v2.yaml`, `openapi/motogp-v1.yaml`),
- **Human-readable Markdown guides** (`docs/`),
- **Anonymized, schema-faithful JSON examples** (`examples/`), and
- **Polite live drift-check tooling** (`scripts/check_api.py`).

## 2. Non-Negotiable Legal & Ethical Guardrails

1. **Public Read-Only `GET` Only**: Never document, probe, or attempt to bypass authenticated, paywalled, DRM-protected, or non-public endpoints.
2. **No Proprietary Code or Media Redistribution**: Never copy JavaScript source code, official logos, images, PDFs, or full rider biographies into this repository.
3. **Synthetic / Anonymized Examples Only**: Keep `examples/*.json` strictly compact and synthetic/anonymized while preserving 100% accurate field names, data types, nullable fields, and upstream quirks.
4. **Polite Probing Only**: Always throttle live `GET` checks (`>= 250ms` delay between requests), send a clean `User-Agent`, stop immediately on `429` or any anti-bot challenge, and never fuzz or brute-force paths.
5. **Descriptive Non-Affiliation**: Keep the non-affiliation disclaimer prominent in `README.md`.

## 3. Documentation & Quality Standards

1. **English Only**: Write all documentation, OpenAPI descriptions, scripts, and commit messages in English.
2. **Verify Before Documenting**: Never guess an endpoint or parameter without verifying its live HTTP status and response shape (or clearly tagging it as unverified).
3. **Keep OpenAPI, Markdown, and `check_api.py` in Sync**:
   - Whenever an endpoint is added, updated, or deprecated (`410 Gone`), update:
     - `openapi/motogp-v2.yaml` or `openapi/motogp-v1.yaml`
     - `docs/v2-endpoints.md` or `docs/v1-endpoints.md`
     - `docs/migration-v1-to-v2.md` & `docs/quirks-and-gotchas.md` (if applicable)
     - `scripts/check_api.py`
4. **Mandatory Validation Before Every Commit**:
   ```bash
   python3 -m py_compile scripts/check_api.py
   python3 -c "import yaml; [yaml.safe_load(open(p)) for p in ['openapi/motogp-v1.yaml', 'openapi/motogp-v2.yaml']]"
   python3 -c "import json, glob; [json.load(open(p)) for p in glob.glob('examples/**/*.json', recursive=True)]"
   ```
5. **Git Workflow**:
   - Use Conventional Commits (`docs(...)`, `feat(...)`, `fix(...)`, `chore(...)`).
   - Never run `git push` or `git push --force` without explicit user confirmation.
