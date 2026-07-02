#!/usr/bin/env python3
"""Compare two source trees by relative path and file hash.

Fast alternative to "git diff --no-index" on large trees.
"""

import argparse
import csv
import hashlib
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

EXCLUDE_DIR_NAMES = [
    '.git', '.svn', '.hg', 'build', 'out', 'bin', 'obj',
    '.vs', 'CMakeFiles', 'thirdparty', 'thirdparty-source',
]

EXCLUDE_FILE_PATTERNS = [
    '.zip', '.7z', '.tar', '.tar.gz', '.obj', '.lib', '.dll',
    '.exe', '.pdb', '.ilk', '.exp', '.idb', '.pch',
]

EXCLUDE_PATH_PATTERNS = [
    'osg-*-build-*', 'osg-*-plugin-*',
]

TEXT_EXTENSIONS = {
    '.c', '.cc', '.cpp', '.cxx', '.h', '.hpp', '.hh', '.hxx',
    '.cmake', '.txt', '.md', '.json', '.xml', '.yml', '.yaml',
    '.inl', '.inc', '.py', '.sh', '.bat', '.ps1', '.rc', '.def',
    '.glsl', '.vert', '.frag', '.geom', '.tcs', '.tes', '.cs',
}

TEXT_FILENAMES = {'CMakeLists', 'Makefile', 'AUTHORS', 'ChangeLog', 'LICENSE', 'README'}


def is_excluded_path(relative_path):
    segments = relative_path.replace('\\', '/').split('/')
    for seg in segments:
        if seg.lower() in (d.lower() for d in EXCLUDE_DIR_NAMES):
            return True

    leaf = os.path.basename(relative_path)
    for pattern in EXCLUDE_FILE_PATTERNS:
        if Path(leaf).suffix.lower() == pattern.lstrip('*').lower():
            return True

    for pattern in EXCLUDE_PATH_PATTERNS:
        if Path(relative_path).match(pattern):
            return True

    return False


def is_text_file(path):
    ext = Path(path).suffix.lower()
    if ext in TEXT_EXTENSIONS:
        return True
    if ext == '' and Path(path).name in TEXT_FILENAMES:
        return True
    return False


def hash_file(path):
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest()


def build_file_map(root):
    root = str(root)
    file_map = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIR_NAMES]
        for fname in filenames:
            full_path = os.path.join(dirpath, fname)
            relative = os.path.relpath(full_path, root)
            if is_excluded_path(relative):
                continue
            file_map[relative] = {
                'full_path': full_path,
                'size': os.path.getsize(full_path),
                'hash': hash_file(full_path),
            }
    return file_map


def main():
    parser = argparse.ArgumentParser(description='Compare two source trees')
    parser.add_argument('left', help='Left (baseline) directory')
    parser.add_argument('right', help='Right (modified) directory')
    parser.add_argument('--output-dir', '-o', help='Output directory')
    parser.add_argument('--generate-diffs', '-d', action='store_true', help='Generate unified diff files')
    parser.add_argument('--max-diff-files', type=int, default=200, help='Max diff files to generate')
    args = parser.parse_args()

    left_root = str(Path(args.left).resolve())
    right_root = str(Path(args.right).resolve())

    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    output_dir = args.output_dir or os.path.join(
        os.path.dirname(left_root), '..', 'build', f'source-compare-{stamp}'
    )
    output_dir = str(Path(output_dir).resolve())
    os.makedirs(output_dir, exist_ok=True)

    print('Comparing source trees...')
    print(f'  Left : {left_root}')
    print(f'  Right: {right_root}')
    print(f'  Out  : {output_dir}')

    left_map = build_file_map(left_root)
    right_map = build_file_map(right_root)

    left_keys = set(left_map.keys())
    right_keys = set(right_map.keys())

    only_left = sorted(left_keys - right_keys)
    only_right = sorted(right_keys - left_keys)
    modified = []
    identical = 0

    for key in left_keys & right_keys:
        if left_map[key]['hash'] == right_map[key]['hash']:
            identical += 1
        else:
            modified.append({
                'relative_path': key,
                'left_size': left_map[key]['size'],
                'right_size': right_map[key]['size'],
                'left_hash': left_map[key]['hash'],
                'right_hash': right_map[key]['hash'],
            })

    modified.sort(key=lambda x: x['relative_path'])

    # Write reports
    summary_lines = [
        'Source tree comparison',
        f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
        '',
        f'Left (baseline):  {left_root}',
        f'Right (modified): {right_root}',
        '',
        f'Excluded directory names: {", ".join(EXCLUDE_DIR_NAMES)}',
        f'Excluded file patterns:   {", ".join(EXCLUDE_FILE_PATTERNS)}',
        f'Excluded path patterns:   {", ".join(EXCLUDE_PATH_PATTERNS)}',
        '',
        f'Left file count:      {len(left_map)}',
        f'Right file count:     {len(right_map)}',
        f'Identical files:      {identical}',
        f'Modified files:       {len(modified)}',
        f'Only in left:         {len(only_left)}',
        f'Only in right:        {len(only_right)}',
    ]

    (Path(output_dir) / 'summary.txt').write_text('\n'.join(summary_lines), encoding='utf-8')
    (Path(output_dir) / 'only-left.txt').write_text('\n'.join(only_left), encoding='utf-8')
    (Path(output_dir) / 'only-right.txt').write_text('\n'.join(only_right), encoding='utf-8')
    (Path(output_dir) / 'modified.txt').write_text(
        '\n'.join(m['relative_path'] for m in modified), encoding='utf-8')

    with open(Path(output_dir) / 'modified.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['relative_path', 'left_size', 'right_size', 'left_hash', 'right_hash'])
        writer.writeheader()
        writer.writerows(modified)

    print()
    print('Summary:')
    for line in summary_lines:
        print(f'  {line}')

    if args.generate_diffs and modified:
        diff_dir = Path(output_dir) / 'diffs'
        diff_dir.mkdir(exist_ok=True)

        diff_count = 0
        for item in modified:
            if diff_count >= args.max_diff_files:
                break

            left_file = left_map[item['relative_path']]['full_path']
            right_file = right_map[item['relative_path']]['full_path']
            if not is_text_file(left_file) or not is_text_file(right_file):
                continue

            safe_name = item['relative_path'].replace('\\', '__').replace('/', '__')
            try:
                result = subprocess.run(
                    ['git', '-C', left_root, 'diff', '--no-index', '--unified=3',
                     '--', left_file, right_file],
                    capture_output=True, text=True
                )
                if result.returncode <= 1:
                    (diff_dir / f'{safe_name}.diff').write_text(result.stdout, encoding='utf-8')
                    diff_count += 1
            except Exception:
                continue

        print()
        print(f'Generated {diff_count} unified diff file(s) under: {diff_dir}')

    print()
    print(f'Report written to: {output_dir}')


if __name__ == '__main__':
    main()
