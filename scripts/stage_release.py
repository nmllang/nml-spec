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
    approved = {doc['path'] for doc in DOCUMENTS.values() if doc['status'] == 'stable' and doc['nml_version'] == '0.5'}
    entries = list(pages(Path('.'), 'versions/v0.5'))
    if not approved or approved != {path.as_posix() for path, _ in entries}:
        raise ValueError('v0.5 freeze required for all documents')
    for path, meta in entries:
        if path.as_posix() not in approved or meta['status'] != 'stable' or meta['nml_version'] != '0.5':
            raise ValueError(f'{path}: v0.5 freeze required')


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
            with Path('redirects.csv').open(encoding='utf8') as f:
                for row in csv.DictReader(f):
                    url = row['new_url']
                    if not url.startswith('/v0.5/'):
                        continue
                    page = out/url.strip('/')/'index.html'
                    anchor = row['new_fragment']
                    if anchor and f'id="{anchor}"' not in page.read_text('utf8'):
                        raise ValueError(f'Missing anchor {anchor} on {url}')
                    aliases.setdefault(url,{})[row['old_fragment']] = anchor
                    if anchor:
                        group = samples.setdefault(url, [])
                        if len(group)<3:
                            group.append(['/'+row['old_file']+'/#'+row['old_fragment'],url,anchor])
                    if not anchor:
                        dest = out/row['old_file']/'index.html'
                        dest.parent.mkdir(exist_ok=True)
                        dest.write_text(f'<script>location.replace("{url}"+location.hash)</script><a href="{url}">NML</a>', 'utf8')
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
