# ADR-009 — Deterministic source packaging and progressive context

Status: implemented in v0.5.1 (engineering decision, not customer G2 approval).

Canonical LF for .py/.sql, sorted paths, fixed Unix metadata, UTC epoch and ZIP_STORED trade larger source archives for reproducibility across compression versions. Preserve historical compressed artifacts and compare canonical content independently. Context planner is advisory, never authorization. Skills use progressive references; historical docs excluded from routine context/export. Native rules and hooks are defense in depth; provider permissions remain the security boundary. Existing four profile semantics, AWS business code/IaC and G0–G6 retained. No platform promotion or new deployment capabilities.
