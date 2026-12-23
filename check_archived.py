"""List the dependencies of a project whose GitHub repository is archived or gone.

    python check_archived.py package-lock.json
    python check_archived.py requirements.txt        (or the output of: pip freeze > requirements.txt)

Needs Python 3.8+ and a GitHub token with no special rights, in GITHUB_TOKEN or from `gh auth login`.
Exit code 1 if anything was found, so it can run in CI. Nothing is installed and nothing in your project is changed.
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO = re.compile(r'github\.com[/:]([A-Za-z0-9][A-Za-z0-9-]*)/([A-Za-z0-9._-]+)')
NOT_OWNERS = {'sponsors', 'orgs', 'features', 'apps', 'marketplace'}


def get(url, data=None, token=None):
    head = {'User-Agent': 'check-archived', 'Accept': 'application/json'}
    if token: head['Authorization'] = 'Bearer ' + token
    with urllib.request.urlopen(urllib.request.Request(url, data, head), timeout=40) as r: return json.load(r)


def names(path):
    text = open(path, encoding='utf-8-sig').read()
    if path.endswith('.json'):
        lock = json.loads(text)
        if 'packages' not in lock: sys.exit('Need a package-lock.json with lockfileVersion 2 or 3 (npm 7 or newer).')
        return 'npm', sorted({v.get('name') or k.split('node_modules/')[-1] for k, v in lock['packages'].items() if 'node_modules/' in k and not v.get('link')})
    return 'pypi', sorted({m[0] for m in (re.match(r'[A-Za-z0-9][A-Za-z0-9._-]*', l.strip()) for l in text.splitlines()) if m})


def repo(urls):
    for u in urls:
        m = REPO.search(u or '')
        if m and m[1].lower() not in NOT_OWNERS: return m[1] + '/' + re.sub(r'\.git$', '', m[2])


def lookup(eco, name):
    try:
        if eco == 'npm':
            d = get('https://registry.npmjs.org/' + urllib.parse.quote(name, safe='@') + '/latest')
            r = d.get('repository') or ''
            return name, repo([r if isinstance(r, str) else r.get('url'), d.get('homepage')])
        i = get(f'https://pypi.org/pypi/{name}/json')['info']; links = i.get('project_urls') or {}
        first = sorted(links, key=lambda k: not re.search('source|repo|code|github', k, re.I))
        return name, repo([links[k] for k in first] + [i.get('home_page')])
    except OSError: return name, None  # private package or a network error: listed as not checked


def states(repos, token):
    out = {}
    for i in range(0, len(repos), 40):
        part = repos[i:i + 40]
        q = ' '.join('r%d:repository(owner:%s,name:%s){isArchived archivedAt nameWithOwner}' % (n, *map(json.dumps, r.split('/'))) for n, r in enumerate(part))
        data = get('https://api.github.com/graphql', json.dumps({'query': '{' + q + '}'}).encode(), token)['data']
        out.update({r: data[f'r{n}'] for n, r in enumerate(part)})
    return out


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    token = os.environ.get('GITHUB_TOKEN') or subprocess.run('gh auth token', shell=True, capture_output=True, text=True).stdout.strip()
    if not token: sys.exit('Set GITHUB_TOKEN, or run: gh auth login')
    eco, pkgs = names(sys.argv[1])
    with ThreadPoolExecutor(8) as pool: found = dict(pool.map(lambda n: lookup(eco, n), pkgs))
    st = states(sorted({r for r in found.values() if r}), token)
    bad = 0
    for p, r in found.items():
        if r and st[r] is None: print(f'{p:32} repository not found       {r}'); bad += 1
        elif r and st[r]['isArchived']: print(f"{p:32} archived {st[r]['archivedAt'][:10]}        {st[r]['nameWithOwner']}"); bad += 1
    print(f"\n{len(pkgs)} packages, {bad} to look at, {sum(not r for r in found.values())} with no GitHub link to check")
    sys.exit(bad > 0)


if __name__ == '__main__': main()
