"""Generate the skills-only Claude directory edition from the full Claude package.

The plugin directory accepts local MCP servers, scripts and non-document files
only from Verified organizations. This edition therefore carries the same 54
skills and the same byte-identical governing references, and nothing that
executes: no MCP server, no Python, no plugin options, no credential.

Run `python3 tools/build_directory_edition.py` to regenerate, or with `--check`
to verify that the committed edition matches what this tool would produce.
"""
import argparse
import json
import re
from pathlib import Path
import shutil
import sys
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT/'plugins/claude/biblical-faith-life'
EDITION = ROOT/'plugins/claude-directory/biblical-faith-life'
TEMPLATES = ROOT/'tools/directory_edition'
ALLOWED = {'.md', '.json', '.png'}
COPIED_ROOT_FILES = ['LICENSE', 'SOURCE_MANIFEST.json', 'REFERENCE_RELOCATION.json', 'assets/icon.png']
TEMPLATE_FILES = ['README.md', 'CLAUDE_HOST.md', 'MCP_RUNTIME.md']
DESCRIPTION = ('Bible study, exegesis, sermons, lessons and ministry writing from a Church of Christ perspective. '
               '54 text-only skills with a preserved v9 library and prompt guidance. Ukrainian by default; English and Russian supported. '
               'Uses bundled references and text in the current request. Review AI output before use.')


# Directory-only capability descriptions; full-edition skills and governing
# references remain untouched. A new derived version distinguishes this
# candidate from the already validated 2.1.0-claude.7 directory draft.
DIRECTORY_VERSION_SUFFIX = '-directory.6'
DIRECTORY_DESCRIPTIONS = {
    'personal-biblical-knowledge-base': 'Prepare a personal biblical study library as text: organize user-supplied materials and citation plans. No storage or cross-session retrieval. Use within the Церква Христова plugin.',
    'bible-content-librarian': 'Organize user-supplied biblical study materials and source excerpts as text. No file indexing, version storage, or cross-session retrieval. Use within Церква Христова or when its convictions are requested.',
}


def directory_skill_bytes(skill):
    raw = skill.read_bytes()
    description = DIRECTORY_DESCRIPTIONS.get(skill.parent.name)
    if description is None:
        return raw
    text = raw.decode('utf-8')
    front, body = text.split('\n---\n', 1)
    front, count = re.subn(r'^description:.*$', 'description: '+json.dumps(description, ensure_ascii=False), front, flags=re.MULTILINE)
    if count != 1:
        raise ValueError('Expected one description in '+str(skill))
    return (front+'\n---\n'+body).encode('utf-8')


def expected():
    """Return {relative path: bytes} for the whole edition."""
    files = {}
    for skill in sorted((FULL/'skills').glob('*/SKILL.md')):
        files[skill.relative_to(FULL).as_posix()] = directory_skill_bytes(skill)
    for ref in sorted((FULL/'skills/biblical-faith-life/references').rglob('*')):
        if ref.is_file():
            if ref.suffix not in ALLOWED:
                raise ValueError('Unexpected reference type: '+str(ref))
            files[ref.relative_to(FULL).as_posix()] = ref.read_bytes()
    for name in COPIED_ROOT_FILES:
        files[name] = (FULL/name).read_bytes()
    for name in TEMPLATE_FILES:
        files[name] = (TEMPLATES/name).read_bytes()
    manifest = json.loads((FULL/'.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    for key in ('mcpServers', 'userConfig'):
        manifest.pop(key)
    # Apply the directory-only text boundary and prompt guidance in isolation.
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        for name, raw in files.items():
            target = directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        subprocess.run(['git', 'apply', str(TEMPLATES / 'text-only.patch')], cwd=directory, check=True)
        files = {name: (directory / name).read_bytes() for name in files}
    manifest['description'] = DESCRIPTION
    manifest['displayName'] = 'Church of Christ'
    manifest['author'] = {'name': 'RESCUE UKRAINE', 'email': 'oleksandr@rescueukraine.com'}
    manifest['homepage'] = 'https://www.rescueukraine.com/'
    manifest['version'] += DIRECTORY_VERSION_SUFFIX
    files['.claude-plugin/plugin.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    return files


def actual():
    if not EDITION.is_dir():
        return {}
    return {p.relative_to(EDITION).as_posix(): p.read_bytes() for p in sorted(EDITION.rglob('*')) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify the committed edition instead of writing it')
    args = parser.parse_args()
    want = expected()
    if args.check:
        have = actual()
        problems = sorted(set(want) ^ set(have)) + sorted(k for k in set(want) & set(have) if want[k] != have[k])
        if problems:
            print('Directory edition is out of date: '+', '.join(problems[:20]), file=sys.stderr)
            return 1
        print(json.dumps({'files': len(want), 'bytes': sum(map(len, want.values())), 'status': 'in sync'}))
        return 0
    if EDITION.exists():
        shutil.rmtree(EDITION)
    for name, data in want.items():
        target = EDITION/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(json.dumps({'files': len(want), 'bytes': sum(map(len, want.values())), 'status': 'written'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
