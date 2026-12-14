"""Archive only reviewed evidence artifacts, never generated project source or credentials."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from scripts.release_check import ROOT, LABS, audit_matrix


def archive(source,output):
    source=Path(source).resolve();output=Path(output).absolute()
    if output.exists() or output.is_symlink() or output.resolve().is_relative_to(source):raise ValueError('Choose a new archive outside evidence directory')
    audit_matrix(ROOT,source,require_report=True)
    files=[source/'matrix-report.json']
    for profile in LABS:
        root=source/profile
        files += [root/'release-report.json',root/'incremental.sqlite',*root.glob('*.log')]
        for directory in ('build','physical','incremental-delta'):
            if (root/directory).exists():files += [p for p in (root/directory).rglob('*') if p.is_file()]
        if (root/'executed.ipynb').is_file():files.append(root/'executed.ipynb')
    with ZipFile(output,'x',compression=ZIP_DEFLATED) as z:
        for p in sorted(set(files)):
            if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(source):raise ValueError('Missing or linked evidence artifact')
            z.write(p,p.relative_to(source).as_posix())
    return output


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    try:print(archive(a.source,a.output))
    except (ValueError,OSError) as exc:p.exit(2,f'Archive blocked: {exc}\n')
