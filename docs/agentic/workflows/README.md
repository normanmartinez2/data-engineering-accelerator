# Stage manifests
These YAML files are declarative guidance only. The coordinator executes tasks and stops after each stage. `design` also creates approved pipeline specifications in the workpack, not production pipeline manifests. `validation` ends at G5; G6 release is a separate human-controlled readiness decision per `quality-gates.md`. None of these manifests deploy resources.

v0.5: common workflows list only core skills. `profiles/<id>/profile.yaml` adds profile-specific skills by gate. `scripts.profile skills --gate G4` provides a read-only candidate list; it does not run a workflow or approve a gate.
