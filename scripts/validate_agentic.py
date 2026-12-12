"""Structural workpack and minimum readiness checks; never approves a gate."""
import argparse
import re
from pathlib import Path
import yaml
from scripts.use_cases import check_use_cases

FIELDS = {'sources': ['id', 'path', 'version', 'access', 'owner'], 'gaps': ['id', 'severity', 'status', 'description', 'owner', 'affected', 'source_refs'], 'requirements': ['id', 'kind', 'status', 'description', 'owner', 'source_refs', 'acceptance'], 'rules': ['id', 'status', 'description', 'requirement_refs', 'source_refs', 'behavior'], 'datasets': ['id', 'status', 'layer', 'name', 'owner', 'classification', 'requirement_refs', 'schema', 'contract_ref'], 'mappings': ['id', 'status', 'source_dataset', 'target_dataset', 'rule_refs', 'fields'], 'pipelines': ['id', 'status', 'requirement_refs', 'dataset_refs', 'mapping_refs', 'stages'], 'stories': ['id', 'epic', 'status', 'description', 'owner_role', 'requirement_refs', 'rule_refs', 'mapping_refs', 'pipeline_refs', 'test_refs', 'depends_on', 'allowed_paths', 'acceptance'], 'test-cases': ['id', 'status', 'level', 'requirement_refs', 'rule_refs', 'input', 'expected'], 'evidence': ['id', 'story_ref', 'test_ref', 'result', 'command', 'executed_at', 'artifact_ref'], 'gates': ['id', 'status', 'reviewer', 'decision_at', 'evidence_ref', 'scope']}
PREFIX = {"sources":"DOC", "gaps":"GAP", "requirements":"(?:FR|NFR)", "rules":"BR", "datasets":"DS", "mappings":"MAP", "pipelines":"PL", "stories":"US", "test-cases":"TC", "evidence":"EV", "gates":"G"}
REFS = {"rules":{"requirement_refs":"requirements"}, "datasets":{"requirement_refs":"requirements"}, "mappings":{"rule_refs":"rules"}, "pipelines":{"requirement_refs":"requirements", "dataset_refs":"datasets", "mapping_refs":"mappings"}, "stories":{"requirement_refs":"requirements", "rule_refs":"rules", "mapping_refs":"mappings", "pipeline_refs":"pipelines", "test_refs":"test-cases", "depends_on":"stories"}, "test-cases":{"requirement_refs":"requirements", "rule_refs":"rules"}}

def check(project, gate=None):
    errors = []
    db = {}
    def err(msg):
        errors.append(msg)
    def seq(v, label):
        if not isinstance(v, list):
            err(f"{label}: expected list")
            return []
        return v
    for name, keys in FIELDS.items():
        path = project / f"{name}.yaml"
        db[name] = {}
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
            if not isinstance(raw, dict) or set(raw) != {name}:
                raise ValueError(f"expected exactly one top-level key: {name}")
            for i, record in enumerate(seq(raw[name], name)):
                if not isinstance(record, dict):
                    err(f"{name}[{i}]: expected object")
                    continue
                if missing := set(keys) - record.keys():
                    err(f"{name}[{i}]: missing {sorted(missing)}")
                    continue
                ident = record["id"]
                pattern = r"G[0-6]" if name == "gates" else PREFIX[name] + r"-[0-9]{3,}"
                if not isinstance(ident, str) or not re.fullmatch(pattern, ident):
                    err(f"{name}[{i}]: invalid ID {ident}")
                    continue
                if ident in db[name]:
                    err(f"Duplicate ID: {ident}")
                    continue
                db[name][ident] = record
        except (OSError, ValueError, yaml.YAMLError) as ex:
            err(f"{name}: {ex}")
    def ref(v, target, label):
        if not isinstance(v, str) or v not in db[target]:
            err(f"{label}: unknown {target} ID {v}")
    def nonempty(v, label):
        if not isinstance(v, str) or not v.strip() or v.strip().lower() in {"tbd", "unknown", "pending"}:
            err(f"{label}: required non-placeholder text")
    def source_refs(rec):
        for item in seq(rec.get("source_refs"), rec["id"] + ".source_refs"):
            if not isinstance(item, dict):
                err(f"{rec['id']}: invalid source reference")
                continue
            sid = item.get("source_id")
            ref(sid, "sources", rec["id"])
            nonempty(item.get("locator"), rec["id"] + ".locator")
            if rec.get("status") == "approved" and isinstance(sid, str) and db["sources"].get(sid, {}).get("access") != "authorized":
                err(f"{rec['id']}: source {sid} not authorized")
    for name, records in db.items():
        for ident, rec in records.items():
            for key, target in REFS.get(name, {}).items():
                for v in seq(rec[key], f"{ident}.{key}"):
                    ref(v, target, f"{ident}.{key}")
            if name in {"gaps", "requirements", "rules"}:
                source_refs(rec)
            if name in {"requirements", "rules", "datasets", "mappings", "pipelines"} and rec["status"] not in ("draft", "approved", "rejected"):
                err(f"{ident}: invalid approval status")
            if name == "sources" and rec["access"] not in ("authorized", "restricted", "unavailable"):
                err(f"{ident}: invalid access")
            if name == "gaps" and (rec["severity"] not in ("blocking", "high", "non-blocking", "future") or rec["status"] not in ("open", "resolved", "accepted-risk")):
                err(f"{ident}: invalid gap status/severity")
            if name == "requirements" and rec["status"] == "approved":
                if not rec["source_refs"] or not seq(rec["acceptance"], ident + ".acceptance"):
                    err(f"{ident}: approved requirement needs source and criteria")
                nonempty(rec["owner"], ident + ".owner")
            if name == "rules" and rec["status"] == "approved" and (not rec["requirement_refs"] or not rec["source_refs"] or not isinstance(rec["behavior"], dict) or not rec["behavior"]):
                err(f"{ident}: approved rule needs requirements, source and behavior")
            if name == "datasets":
                if rec["layer"] not in ("source", "bronze", "silver", "gold", "quarantine"):
                    err(f"{ident}: invalid layer")
                cols = seq(rec["schema"], ident + ".schema")
                names = []
                for col in cols:
                    if not isinstance(col, dict) or not {"name", "type", "nullable"} <= col.keys() or not isinstance(col["name"], str) or not isinstance(col["nullable"], bool):
                        err(f"{ident}: invalid schema field")
                    else:
                        names.append(col["name"])
                if len(names) != len(set(names)):
                    err(f"{ident}: duplicate fields")
                if rec["status"] == "approved" and (not cols or not rec["requirement_refs"] or not rec["contract_ref"]):
                    err(f"{ident}: missing approved contract/schema or requirements")
            if name == "mappings":
                for key in ("source_dataset", "target_dataset"):
                    ref(rec[key], "datasets", ident)
                for field in seq(rec["fields"], ident + ".fields"):
                    if not isinstance(field, dict) or not {"source","target","transform","rule_refs"} <= field.keys():
                        err(f"{ident}: invalid mapping field")
                        continue
                    for v in seq(field["rule_refs"], ident + ".field.rule_refs"):
                        ref(v, "rules", ident)
                    for key, dataset in (("source", "source_dataset"), ("target", "target_dataset")):
                        dsid = rec[dataset]
                        if not isinstance(dsid, str):
                            continue
                        names = [c.get("name") for c in db["datasets"].get(dsid, {}).get("schema", []) if isinstance(c, dict)]
                        if field[key] not in names and not (key == "source" and field[key] is None):
                            err(f"{ident}: {key} field {field[key]} not in {dsid}")
                    nonempty(field["transform"], ident + ".transform")
            if name == "stories":
                if rec["status"] not in ("draft", "ready", "in-progress", "done", "blocked"):
                    err(f"{ident}: invalid story status")
                if rec["status"] in ("ready", "in-progress", "done"):
                    for key in ("requirement_refs", "test_refs", "allowed_paths", "acceptance"):
                        if not seq(rec[key], ident + "." + key):
                            err(f"{ident}: missing {key}")
                    nonempty(rec["owner_role"], ident + ".owner_role")
                    covered = {v for tid in rec["test_refs"] if isinstance(tid, str) for v in db["test-cases"].get(tid, {}).get("requirement_refs", []) if isinstance(v, str)}
                    if any(v not in covered for v in rec["requirement_refs"] if isinstance(v, str)):
                        err(f"{ident}: test references do not cover story requirements")
            if name == "evidence":
                ref(rec["story_ref"], "stories", ident)
                ref(rec["test_ref"], "test-cases", ident)
                if rec["result"] not in ("passed", "failed", "skipped"):
                    err(f"{ident}: invalid test result")
                for key in ("command", "artifact_ref"):
                    nonempty(rec[key], ident + "." + key)
                if not rec["executed_at"]:
                    err(f"{ident}: missing execution timestamp")
            if name == "gates":
                if rec["status"] not in ("approved", "rejected"):
                    err(f"{ident}: invalid gate status")
                for key in ("reviewer", "evidence_ref", "scope"):
                    nonempty(rec[key], ident + "." + key)
                if not rec["decision_at"]:
                    err(f"{ident}: missing decision date")
    def cycles(graph, label):
        active, done = set(), set()
        def visit(node):
            if node in active:
                err(f"{label}: cycle at {node}")
                return
            if node in done:
                return
            active.add(node)
            for dep in graph.get(node, []):
                if isinstance(dep, str):
                    if dep not in graph:
                        err(f"{label}: unknown dependency {dep}")
                    else:
                        visit(dep)
            active.remove(node)
            done.add(node)
        for node in graph:
            visit(node)
    cycles({k:seq(v["depends_on"], k+".depends_on") for k,v in db["stories"].items()}, "stories")
    for ident, rec in db["pipelines"].items():
        graph = {}
        for stage in seq(rec["stages"], ident + ".stages"):
            if not isinstance(stage, dict) or not {"id","dataset_ref","depends_on"} <= stage.keys() or not isinstance(stage["id"], str):
                err(f"{ident}: invalid stage")
                continue
            if stage["id"] in graph:
                err(f"{ident}: duplicate stage {stage['id']}")
            graph[stage["id"]] = seq(stage["depends_on"], ident + ".depends_on")
            ref(stage["dataset_ref"], "datasets", ident)
            if stage["dataset_ref"] not in rec["dataset_refs"]:
                err(f"{ident}: stage dataset not in dataset_refs")
        cycles(graph, ident)
    if gate:
        n = int(gate[1])
        for i in range(n):
            if db["gates"].get(f"G{i}", {}).get("status") != "approved":
                err(f"{gate}: prior gate G{i} has no recorded approval")
        if not any(s["access"] == "authorized" for s in db["sources"].values()):
            err("No authorized source registered")
        for ident, gap in db["gaps"].items():
            if gap["severity"] == "blocking" and gap["status"] != "resolved":
                err(f"Unresolved blocking gap: {ident}")
        def need_file(name):
            f = project / name
            if not f.is_file() or not f.read_text(encoding="utf-8-sig").strip():
                err(f"Missing narrative: {name}")
        need_file("discovery-assessment.md")
        def approved(name):
            items = [r for r in db[name].values() if r["status"] == "approved"]
            if not items:
                err(f"No approved records: {name}")
            if any(r["status"] == "draft" for r in db[name].values()):
                err(f"Unresolved drafts in active scope: {name}")
            return {r["id"] for r in items}
        if n >= 1:
            reqs, rules = approved("requirements"), approved("rules")
            need_file("requirements-summary.md")
        if n >= 2:
            for name in ("datasets", "mappings", "pipelines"):
                approved(name)
            need_file("architecture-review.md")
            for name, ids, key in (("requirements", reqs, "requirement_refs"), ("rules", rules, "rule_refs")):
                covered = {v for t in db["test-cases"].values() if t["status"] == "planned" for v in t[key] if isinstance(v, str)}
                for v in sorted(ids - covered):
                    err(f"No planned test for {v}")
        if n >= 3:
            need_file("implementation-plan.md")
            need_file("dependencies.md")
            ready = [s for s in db["stories"].values() if s["status"] in ("ready", "in-progress", "done")]
            if not ready:
                err("No ready implementation story")
            covered = {v for s in ready for v in s["requirement_refs"] if isinstance(v, str)}
            for v in sorted(reqs - covered):
                err(f"No ready story for {v}")
        if n >= 4:
            need_file("definition-of-done-review.md")
            # Conservative: each selected ready/in-progress/done story must have passing evidence for every test.
            for s in ready:
                for tid in s["test_refs"]:
                    matches = [e for e in db["evidence"].values() if e["story_ref"] == s["id"] and e["test_ref"] == tid]
                    if not matches or matches[-1]["result"] != "passed":
                        err(f"Missing latest passing evidence: {s['id']}/{tid}")
        if n >= 5:
            need_file("traceability-report.md")
        if n >= 6:
            need_file("release-readiness.md")
    errors.extend(check_use_cases(project, db, gate))
    if gate:
        from scripts import profile_registry as registry
        if project.resolve()==(registry.ROOT/'docs/project').resolve() and registry.config()['workspace']=='project':
            from scripts.delivery_mode import gate_requirements
            try: errors.extend(gate_requirements(registry.ROOT,gate))
            except (ValueError,OSError) as exc: errors.append('Delivery mode invalid: '+str(exc))
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", default="docs/project", type=Path)
    p.add_argument("--gate", choices=[f"G{i}" for i in range(7)])
    args = p.parse_args()
    try:
        from scripts import profile_registry as registry
        if args.gate and args.project.resolve().parent == (registry.ROOT/'docs/project/increments').resolve():
            from scripts.increment import check_gate
            errors = check_gate(registry.ROOT,args.project.name,args.gate)
        elif args.gate and args.project.resolve()==(registry.ROOT/'docs/project').resolve() and (registry.ROOT/'docs/project/foundation/environments.yaml').is_file():
            errors=['RC3: select an explicit increment with scripts.increment check --id INC-... --gate G...']
        else:
            errors = check(args.project, args.gate)
    except (TypeError, KeyError, ValueError, AttributeError) as ex:
        errors = [f"Malformed artifact: {ex}"]
    if errors:
        print("NOT READY / INVALID")
        for e in errors:
            print("-", e)
        return 1
    if not (args.project / "use-cases.yaml").is_file():
        print("Legacy workpack: no use-case catalog; v0.3 use-case readiness not assessed.")
    print("Structural checks passed. No human approval is implied.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
