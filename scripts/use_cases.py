"""Validate the optional v0.3 use case catalog without mutating approvals."""
from datetime import datetime
import re
from pathlib import Path
import yaml

FIELDS = {"id", "name", "description", "status", "business_objective", "business_owner",
          "requirement_refs", "rule_refs", "depends_on", "acceptance", "dataset_refs", "pipeline_refs"}
LINKS = {"requirement_refs": "requirements", "rule_refs": "rules",
         "dataset_refs": "datasets", "pipeline_refs": "pipelines", "depends_on": "use-cases"}


def check_use_cases(project: Path, db: dict, gate: str | None = None) -> list[str]:
    errors = []
    catalog = project / "use-cases.yaml"
    # Historical v0.2 packs remain valid; references to a missing catalog never pass.
    present = catalog.is_file()
    records = {}
    def fail(message):
        errors.append(message)
    def text(value):
        return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in {"tbd", "pending", "unknown"}
    def strings(value, label):
        if not isinstance(value, list) or not all(text(x) for x in value):
            fail(f"{label}: expected list of non-placeholder strings")
            return []
        if len(set(value)) != len(value):
            fail(f"{label}: duplicate references or values")
        return value
    if present:
        try:
            raw = yaml.safe_load(catalog.read_text(encoding="utf-8-sig"))
            if not isinstance(raw, dict) or set(raw) != {"use-cases"} or not isinstance(raw["use-cases"], list):
                raise ValueError("expected use-cases list")
            for i, item in enumerate(raw["use-cases"]):
                if not isinstance(item, dict) or FIELDS - item.keys():
                    fail(f"use-cases[{i}]: missing required fields or invalid record")
                    continue
                uid = item["id"]
                if not isinstance(uid, str) or not re.fullmatch(r"UC-[0-9]{3,}", uid):
                    fail(f"use-cases[{i}]: invalid ID")
                    continue
                if uid in records:
                    fail(f"Duplicate ID: {uid}")
                    continue
                records[uid] = item
        except (OSError, ValueError, yaml.YAMLError) as exc:
            fail(f"use-cases: {exc}")
    db = {**db, "use-cases": records}
    approved = {}
    graph = {}
    for uid, item in records.items():
        for field in ("name", "description", "business_objective"):
            if not text(item[field]):
                fail(f"{uid}.{field}: required text")
        if item["status"] not in ("draft", "approved", "rejected"):
            fail(f"{uid}: invalid status")
        for field, target in LINKS.items():
            vals = strings(item[field], f"{uid}.{field}")
            for val in vals:
                if val not in db[target]:
                    fail(f"{uid}.{field}: unknown {target} ID {val}")
            if field == "depends_on":
                graph[uid] = vals
        criteria = strings(item["acceptance"], f"{uid}.acceptance")
        if item["status"] == "approved":
            approved[uid] = item
            if not criteria or not item["requirement_refs"] or not text(item["business_owner"]):
                fail(f"{uid}: approved use case needs owner, requirements and criteria")
            if not text(item.get("approved_by")):
                fail(f"{uid}: missing human approval identity")
            try:
                stamp = datetime.fromisoformat(str(item.get("approved_at", "")).replace("Z", "+00:00"))
                if stamp.tzinfo is None:
                    raise ValueError("timezone required")
            except ValueError:
                fail(f"{uid}: approval timestamp must be ISO 8601 with timezone")
            for field in ("requirement_refs", "rule_refs"):
                for val in strings(item[field], f"{uid}.{field}"):
                    if db[LINKS[field]].get(val, {}).get("status") != "approved":
                        fail(f"{uid}: {val} is not approved")
            for dep in graph.get(uid, []):
                if records.get(dep, {}).get("status") != "approved":
                    fail(f"{uid}: prerequisite {dep} not approved")
    visiting, done = set(), set()
    def visit(uid):
        if uid in visiting:
            fail(f"use-cases: cycle at {uid}")
            return
        if uid in done:
            return
        visiting.add(uid)
        for dep in graph.get(uid, []):
            if dep in graph:
                visit(dep)
        visiting.remove(uid)
        done.add(uid)
    for uid in graph:
        visit(uid)
    for name in ("requirements", "rules", "datasets", "mappings", "pipelines", "stories", "test-cases", "evidence"):
        for ident, rec in db[name].items():
            if "use_case_refs" in rec:
                for uid in strings(rec["use_case_refs"], f"{ident}.use_case_refs"):
                    if uid not in records:
                        fail(f"{ident}: unknown use case ID {uid}")
    if gate and present and gate != "G0":
        if not approved:
            fail("No approved records: use-cases")
        if any(r["status"] == "draft" for r in records.values()):
            fail("Unresolved drafts in active scope: use-cases")
        reqs = {k for k, r in db["requirements"].items() if r["status"] == "approved"}
        coverage = {r for uc in approved.values() for r in strings(uc["requirement_refs"], uc["id"])}
        for rid in sorted(reqs - coverage):
            fail(f"No approved use case for {rid}")
        n = int(gate[1])
        if n >= 2:
            for uid, uc in approved.items():
                for field in ("dataset_refs", "pipeline_refs"):
                    vals = strings(uc[field], uid + "." + field)
                    if not vals:
                        fail(f"{uid}: missing {field} at G2")
                    for val in vals:
                        if db[LINKS[field]].get(val, {}).get("status") != "approved":
                            fail(f"{uid}: {val} is not approved at G2")
                tests = [t for t in db["test-cases"].values() if t["status"] == "planned" and uid in (t.get("use_case_refs") or [])]
                if not tests:
                    fail(f"{uid}: no planned use-case test at G2")
                for key in ("requirement_refs", "rule_refs"):
                    covered = {v for t in tests for v in strings(t[key], t["id"])}
                    for v in set(strings(uc[key], uid)) - covered:
                        fail(f"{uid}: no linked planned test for {v}")
        if n >= 3:
            ready = [s for s in db["stories"].values() if s["status"] in ("ready", "in-progress", "done")]
            for uid, uc in approved.items():
                linked = [s for s in ready if uid in (s.get("use_case_refs") or [])]
                covered = {v for s in linked for v in strings(s["requirement_refs"], s["id"])}
                for v in set(strings(uc["requirement_refs"], uid)) - covered:
                    fail(f"{uid}: no linked ready story for {v}")
                if n >= 4:
                    linked_tests = {t["id"] for t in db["test-cases"].values() if t["status"] == "planned" and uid in (t.get("use_case_refs") or [])}
                    story_tests = {t for s in linked for t in strings(s["test_refs"], s["id"])}
                    for tid in sorted(linked_tests - story_tests):
                        fail(f"{uid}: planned test {tid} not covered by a ready story")
    return errors
