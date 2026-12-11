# Agent Modification Journal Protocol

To guarantee continuity, fast API drift tracking, and safe collaboration across multiple AI agents and sessions, **every agent MUST log all meaningful modifications** in `.agents/journal/`.

---

## 1. File Structure

```text
.agents/journal/
├── LATEST.md      # Rolling index of the 10 most recent entries + Active Issues / Known Gotchas
├── TEMPLATE.md    # Canonical entry format to copy for every new entry
└── YYYY-MM.md     # Complete monthly archive (e.g., 2026-12.md), newest entries at the top
```

- **Versioned in Git**: All journal files are tracked in Git so every machine, branch, and agent shares the same audit trail.
- **Monthly rotation**: When a new calendar month starts, create `.agents/journal/YYYY-MM.md` and restart numbering at `#001`.
- **Order**: Keep entries in **reverse chronological order** (newest entry at the top of the file).

---

## 2. Entry Numbering & Traceability

- Every entry receives a unique ID: `YYYY-MM#NNN` (zero-padded 3 digits, e.g., `2026-12#001`, `2026-12#002`).
- Check the top entry of `.agents/journal/YYYY-MM.md` before choosing the next number.
- Reference the exact same ID in the Git commit trailer:
  ```text
  Journal-Ref: 2026-12#001
  ```

---

## 3. When to Write a Journal Entry

Write an entry **before every commit** that changes OpenAPI specs, Markdown docs, examples, scripts, CI workflows, or agent rules.

### Required Fields (See `TEMPLATE.md`)
1. **ID & Title**: `## [YYYY-MM#NNN] <Short descriptive title>`
2. **Metadata**: Timestamp (UTC ISO-8601), Agent identifier, Git branch, Scope (`v1`, `v2`, `openapi`, `examples`, `scripts`, `docs`, `agents`, `ci`), and Commit reference (`Linked via Journal-Ref: YYYY-MM#NNN`).
3. **Summary**: 1–3 sentences explaining **what** changed and **why**.
4. **Files Changed**: Exact relative paths with `[NEW]`, `[MOD]`, or `[DEL]` tags.
5. **Key Decisions & Live API Observations**: Observed HTTP status codes, newly deprecated routes (`410 Gone`), or schema quirks.
6. **Verification**: Exact commands executed (YAML/JSON/`py_compile`/`check_api.py`) and pass/fail results.
7. **Known Issues / Follow-ups**: Unresolved caveats, TODOs, or next endpoints to verify.

---

## 4. Maintaining `LATEST.md`

Whenever you add an entry to `.agents/journal/YYYY-MM.md`:
1. Copy the new entry (or a concise complete version of it) to the top of `.agents/journal/LATEST.md`.
2. Trim `LATEST.md` so it retains at most the **10 most recent entries** (older entries remain permanently in `YYYY-MM.md`).
3. Update the **`Active Issues & Known Gotchas`** section at the top of `LATEST.md` whenever you observe or resolve API drift.
