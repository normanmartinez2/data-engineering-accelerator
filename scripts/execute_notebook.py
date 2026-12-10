"""Execute only the bundled synthetic notebook using an explicit local kernel."""
from pathlib import Path
import argparse
from nbclient import NotebookClient
import nbformat
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kernel", default="python3")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Output exists; preserve existing execution evidence")
    nb = nbformat.read(ROOT / "notebooks/examples/uc001_customer_analytics.ipynb", as_version=4)
    nbformat.validate(nb)
    NotebookClient(nb, timeout=600, kernel_name=args.kernel, resources={"metadata":{"path": str(ROOT)}}).execute()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        nbformat.write(nb, f)

if __name__ == "__main__":
    main()
