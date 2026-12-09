"""Apply the exact reviewed presentation after the unchanged original release build.

Only public website bodies enumerated by the adjacent manifest may change.
The native inputs, generator, kit builder and original download bytes are untouched.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import tempfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def safe_name(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '\\' in name or any(x in ('', '.', '..') for x in p.parts) or p.as_posix() != name:
        raise ValueError('Unsafe manifest path: ' + repr(name))
    return name


def rows_to_map(rows):
    out = {}
    for row in rows:
        name = safe_name(row['path'])
        if name in out or not isinstance(row['bytes'], int) or row['bytes'] < 0:
            raise ValueError('Invalid or repeated manifest member: ' + name)
        if len(row['sha256']) != 64 or any(c not in '0123456789abcdef' for c in row['sha256']):
            raise ValueError('Invalid SHA-256: ' + name)
        out[name] = {'bytes': row['bytes'], 'sha256': row['sha256']}
    if len({n.casefold() for n in out}) != len(out):
        raise ValueError('Case-ambiguous manifest paths')
    return out


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Expected a real directory: ' + str(root))
    result = {}
    for p in root.rglob('*'):
        if p.is_symlink():
            raise ValueError('Symlink forbidden: ' + str(p))
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError('Nonregular filesystem member: ' + str(p))
        name = safe_name(p.relative_to(root).as_posix())
        result[name] = {'bytes': p.stat().st_size, 'sha256': digest(p)}
    return result


def require_exact(actual, expected, label):
    if actual == expected:
        return
    changed = sorted(k for k in actual.keys() & expected.keys() if actual[k] != expected[k])
    raise ValueError(label + ' differs: ' + json.dumps({
        'missing': sorted(expected.keys() - actual.keys()),
        'extra': sorted(actual.keys() - expected.keys()), 'changed': changed}, separators=(',', ':')))


def run(site, manifest_path, expected_manifest_sha, receipt):
    if digest(manifest_path) != expected_manifest_sha:
        raise ValueError('Overlay manifest identity differs from the workflow binding')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest.get('schema') != 'forensic-reviewed-presentation-overlay-v1':
        raise ValueError('Unsupported overlay manifest')
    before = rows_to_map(manifest['before_files'])
    after = rows_to_map(manifest['after_files'])
    changes = rows_to_map(manifest['overlay_files'])
    if len(before) != 54 or len(after) != 57 or len(changes) != 15:
        raise ValueError('Unexpected reviewed surface counts')
    actual_delta = {k: v for k, v in after.items() if before.get(k) != v}
    if not before.keys() <= after.keys() or actual_delta != changes:
        raise ValueError('Overlay must be the exact additive/replacement delta without deletion')
    downloads = {k: v for k, v in before.items() if k.startswith('downloads/')}
    if not downloads or {k: v for k, v in after.items() if k.startswith('downloads/')} != downloads:
        raise ValueError('Reviewed downloads must remain byte-identical')
    overlay = manifest_path.parent / 'presentation-r2-overlay'
    require_exact(inventory(overlay), changes, 'Overlay input inventory')
    actual = inventory(site)
    if actual == after:
        state = 'ALREADY_APPLIED_EXACTLY_VERIFIED'
    else:
        require_exact(actual, before, 'Original generated P1 website preimage')
        parent = site.parent
        with tempfile.TemporaryDirectory(prefix='.reviewed-forensic-', dir=parent) as temporary:
            staging = Path(temporary) / 'pages'
            backup = Path(temporary) / 'original-pages'
            shutil.copytree(site, staging)
            for name in sorted(changes):
                destination = staging / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(overlay / name, destination)
            require_exact(inventory(staging), after, 'Staged complete R2 website')
            os.replace(site, backup)
            try:
                os.replace(staging, site)
            except BaseException:
                os.replace(backup, site)
                raise
        state = 'APPLIED_EXACTLY_VERIFIED'
    require_exact(inventory(site), after, 'Final complete R2 website')
    result = {'status': state, 'baseline_commit': manifest['baseline_commit'],
              'manifest_sha256': expected_manifest_sha, 'before_files': len(before),
              'after_files': len(after), 'overlay_files': len(changes),
              'preserved_downloads': sorted(downloads),
              'complete_body_verification': 'MATCH', 'financial_or_analytical_execution': False}
    if receipt:
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, separators=(',', ':')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, default=Path(__file__).with_name('presentation-r2-overlay-manifest.json'))
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    try:
        run(args.site.resolve(), args.manifest.resolve(), args.manifest_sha256, args.receipt.resolve() if args.receipt else None)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, 'Reviewed Forensic overlay refused: ' + str(error) + '\n')
