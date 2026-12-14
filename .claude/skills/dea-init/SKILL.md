---
name: dea-init
description: Initialize one neutral internal project inside the extracted Accelerator after explicit human preview approval.
disable-model-invocation: true
---
# dea-init

Read CLAUDE.md and [full procedure](references/full-procedure.md).

Extracted RC9 outer instance only. Run `python -m scripts.instance doctor`; stop on failure. Ask for the project code (3–63 lowercase letters/digits/hyphens, beginning with a letter, ending alphanumerically), type, mode and optional DevOps choices. Default greenfield/standard, CI/CD and infrastructure pending, delivery manual. No parent path: target is the direct child `<outer>/<code>`. Do not ask for a cloud/profile. Run `python -m scripts.instance preview --name <slug>` with explicit selected flags. Show destination, options, neutral profile and real confirmation hash; only after explicit subsequent human confirmation run `python -m scripts.instance create --name <slug> ... --confirm-plan <hash>`. Use the same options and safely quoted literal arguments. Never bypass tools, expand shell syntax or retry partial creation. Report actual result; stay in SAME outer Code session and run `/dea-start`. One instance supports one project. New client = new extraction. No Git init, cloud or approvals. See docs/agentic/self-contained-instance-guide.md.
