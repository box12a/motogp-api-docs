# Documentation, OpenAPI 3.1, and Compliance Standards

Mandatory quality checklist for every documentation, OpenAPI, example, or script update in **motogp-api-docs**.

---

## 1. OpenAPI 3.1.0 Conventions

- Keep `openapi/motogp-v1.yaml` and `openapi/motogp-v2.yaml` valid **OpenAPI 3.1.0** YAML (`type: [string, "null"]` for nullable fields, `format: uuid` / `format: uri` where applicable).
- Every path must define:
  - `tags`, `operationId` (camelCase), `summary`, and `parameters` (`in`, `required`, `schema`).
  - Documented HTTP response codes (`200`, `400`, `404`, `410` as observed live).
- Mark retired endpoints with `deprecated: true` and explain the replacement in `summary`/`description`.
- Never model fields as `integer` when upstream can emit floats (e.g., `points: number` for `.5` Moto2 half-points).

## 2. Synchronization Across Artifacts

When adding, modifying, or deprecating an endpoint, keep all four layers aligned:
1. `openapi/motogp-v1.yaml` or `openapi/motogp-v2.yaml`
2. `docs/v1-endpoints.md` or `docs/v2-endpoints.md` (and `docs/migration-v1-to-v2.md` / `docs/quirks-and-gotchas.md` when applicable)
3. `examples/v1/` or `examples/v2/` (if a new response shape is introduced)
4. `scripts/check_api.py` (add a polite `GET` check with expected status code)

## 3. Legal & Ethical Checklist

- **Public `GET` routes only**: never document authenticated, paywalled, or private endpoints.
- **No copied JS or media**: never paste code from `motogp.com` bundles, logos, images, or rider biographies.
- **Synthetic anonymized examples**: use placeholder names (`Alex Example`, `Example Factory Team`) and neutral UUIDs (`00000000-0000-4000-8000-...`) while preserving 100% authentic JSON keys, types, nullables, and upstream quirks.
- **Polite drift checks**: keep `DELAY_SEC >= 0.25` in `scripts/check_api.py` and stop immediately on HTTP `429`.

## 4. Mandatory Validation Commands

Run all three offline checks before every commit:

```bash
python3 -m py_compile scripts/check_api.py
python3 -c "import yaml; [yaml.safe_load(open(p)) for p in ['openapi/motogp-v1.yaml', 'openapi/motogp-v2.yaml']]"
python3 -c "import json, glob; [json.load(open(p)) for p in glob.glob('examples/**/*.json', recursive=True)]"
```
