"""Build an isolated local mike candidate. Never pushes or moves tags."""
import argparse
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from migrate_spec import DOCUMENTS
from build_site_meta import build_meta, pages

BASE = 'https://spec.nml-lang.org'


def run(*cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)


def check_freeze():
    from migrate_spec import document_pages
    approved = set()
    statuses = set()
    for doc in DOCUMENTS.values():
        if doc['nml_version'] == '0.5':
            statuses.add(doc['status'])
            if doc['status'] in ('stable', 'draft'):
                approved.update(document_pages(doc))
    entries = list(pages(Path('.'), 'versions/v0.5'))
    if (not approved or approved != {path.as_posix() for path, _ in entries}
            or statuses not in ({'draft'}, {'stable'})):
        raise ValueError('v0.5 release requires consistent status for all documents')
    status = next(iter(statuses))
    for path, meta in entries:
        if path.as_posix() not in approved or meta['status'] != status or meta['nml_version'] != '0.5':
            raise ValueError(f'{path}: v0.5 release requires consistent status')


def stage(preview):
    if not preview:
        check_freeze()
    branch = 'nml-candidate'
    if subprocess.run(['git','show-ref','--verify','--quiet','refs/heads/'+branch]).returncode == 0:
        raise ValueError('Use a fresh checkout for staging')
    if subprocess.run(['git','show-ref','--verify','--quiet','refs/remotes/origin/gh-pages']).returncode == 0:
        run('git','branch',branch,'origin/gh-pages')
    opts = ['-b',branch,'-F','mkdocs-release.yml','--ignore-remote-status']
    run('mike','deploy','--update-aliases','--alias-type','redirect','v0.5','latest',*opts)
    run('mike','set-default','v0.5',*opts)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)/'site'
        run('git','worktree','add',str(out),branch)
        try:
            build_meta(Path.cwd(),BASE,out,'versions/v0.5')
            aliases = {}
            samples = {}
            stubs = {}
            legacy = {}
            with Path('redirects.csv').open(encoding='utf8') as f:
                rows = [row for row in csv.DictReader(f) if row['new_url'].startswith('/v0.5/')]
            for row in rows:
                url = row['new_url']
                page = out/url.strip('/')/'index.html'
                anchor = row['new_fragment']
                if anchor and f'id="{anchor}"' not in page.read_text('utf8'):
                    raise ValueError(f'Missing anchor {anchor} on {url}')
                if row['old_fragment']:
                    aliases.setdefault(url,{})[row['old_fragment']] = anchor
                    legacy.setdefault(row['old_file'],{})[row['old_fragment']] = [url, anchor]
                    group = samples.setdefault(url, [])
                    if len(group)<3:
                        group.append(['/'+row['old_file']+'/#'+row['old_fragment'],url,anchor])
                else:
                    stubs[row['old_file']] = url
            for old_file, landing in stubs.items():
                dest = out/old_file/'index.html'
                dest.parent.mkdir(exist_ok=True)
                stub = ('<script>const routes=' + json.dumps(legacy.get(old_file,{})) + ';' + '''
const h=decodeURIComponent(location.hash.slice(1));
const hit=routes[h];
location.replace((hit?hit[0]:''' + json.dumps(landing) + ''')+'#'+encodeURIComponent(hit?hit[1]:h));
</script><a href="''' + landing + '">NML</a>')
                dest.write_text(stub, 'utf8')
            for url, lookup in aliases.items():
                page = out/url.strip('/')/'index.html'
                script = '<script>const anchors = '+json.dumps(lookup)+''';
function resolveOldAnchor(){
  const id=anchors[decodeURIComponent(location.hash.slice(1))];
  if(id && !document.getElementById(decodeURIComponent(location.hash.slice(1)))) location.replace('#'+encodeURIComponent(id));
}
addEventListener('hashchange',resolveOldAnchor);
resolveOldAnchor();</script>'''
                page.write_text(page.read_text('utf8').replace('</body>',script+'</body>'),'utf8')
            for name in ['index.html','versions.json','latest/index.html','v0.5/search/search_index.json']:
                if not (out/name).is_file():
                    raise ValueError(f'Missing {name}')
            run(sys.executable,'site-kit/scripts/check-output.py',str(out),'versions/v0.5',BASE)
            run('node','site-kit/tests/rendered.spec.mjs',str(out),'--candidate',json.dumps(sum(samples.values(),[])))
            run('git','add','-A',cwd=out)
            run('git','commit','--allow-empty','-m','Verify and index v0.5 candidate',cwd=out)
        finally:
            run('git','worktree','remove','--force',str(out))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    stage(parser.parse_args().preview)
