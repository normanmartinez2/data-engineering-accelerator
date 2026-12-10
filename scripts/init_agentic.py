"""Initialize an empty workpack without overwriting existing project artifacts."""
from pathlib import Path
import argparse
import shutil

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", default="docs/project")
    args = p.parse_args()
    dest = Path(args.project)
    dest.mkdir(parents=True, exist_ok=True)
    for template in sorted((ROOT / "docs/agentic/templates").glob("*.yaml")):
        out = dest / template.name
        if not out.exists():
            shutil.copyfile(template, out)
    status = dest / "status.md"
    if not status.exists():
        status.write_text("# Current project status\n\nNot started. No gates approved. Next: G0 discovery.\n", encoding="utf-8")
    print(f"Workpack initialized (existing files preserved): {dest}")

if __name__ == "__main__":
    main()
