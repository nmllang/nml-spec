#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import posixpath
import re
from pathlib import Path

import csv
import sys
import yaml
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'site-kit/scripts'))
from site_routes import route

DOCUMENTS = yaml.safe_load((HERE / 'documents.yml').read_text('utf8'))
ANCHORS = yaml.safe_load((HERE / 'anchors.yml').read_text('utf8'))
MAPPING = {name: doc['path'] for name, doc in DOCUMENTS.items()}

EXTERNAL = {
    "nml-migration-guide-v0.5-draft.md": "https://book.nml-lang.org/migration/",
}

HEADING = re.compile(r"^(#{2,4})\s+(.*)$", re.M)
LINK = re.compile(r"\]\(([^)\s]+)\)")


def slug(text: str) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.strip().lower()).strip("-")
    return f"spec-{cleaned}"


def github_slug(text: str) -> str:
    cleaned = text.strip().lower().replace(".", "")
    return re.sub(r"[^\w\u4e00-\u9fff]+", "-", cleaned).strip("-")


def add_ids(body: str, rel="") -> str:
    used = set()
    def repl(match: re.Match[str]) -> str:
        level, title = match.group(1), match.group(2).strip()
        if "{#" in title:
            return match.group(0)
        anchor = ANCHORS.get(rel, {}).get(title, slug(title))
        original = anchor
        i = 0
        while anchor in used:
            i += 1
            anchor = f'{original}-{i}'
        used.add(anchor)
        return f"{level} {title} {{#{anchor}}}"
    lines = []
    fence = None
    for line in body.splitlines(keepends=True):
        marker = re.match(r'^[ ]{0,3}(`{3,}|~{3,})',line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            line = HEADING.sub(repl,line)
        lines.append(line)
    return ''.join(lines)


def rewrite_links(body: str, current_rel: str) -> str:
    id_map = {
        github_slug(match.group(2).strip()): slug(match.group(2).strip())
        for match in HEADING.finditer(body)
    }

    def repl(match: re.Match[str]) -> str:
        target = match.group(1)
        if target.startswith("#"):
            old = target[1:].split("?", 1)[0]
            new = id_map.get(unquote(old))
            return f"](#{new})" if new else "](#)"
        file_part = target.split("#", 1)[0].split("?", 1)[0]
        if file_part in EXTERNAL:
            return f"]({EXTERNAL[file_part]})"
        if file_part in MAPPING:
            rel = MAPPING[file_part]
            if rel.startswith("versions/v0.5/"):
                if current_rel.startswith("docs/"):
                    new = "https://spec.nml-lang.org" + route(rel)
                else:
                    new = posixpath.relpath(rel, start=posixpath.dirname(current_rel) or ".")
            elif rel.startswith("docs/"):
                new = "https://spec.nml-lang.org/dev/" + rel[len("docs/"):].removesuffix(".md") + "/"
            else:
                new = rel
            return f"]({new})"
        return match.group(0)

    return LINK.sub(repl, body)


def render(src, body):
    meta = DOCUMENTS[src].copy()
    rel = meta.pop('path')
    meta.pop('pages', None)
    meta.update(canonical=route(rel), translation=False)
    header = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
    body = re.sub(r'\[([^\]]+)\]\(https://book\.nml-lang\.org/[^)]*\)', r'\1（筹备中）', body)
    body = body.replace('\x08eta', r'\beta')
    body = body.replace('**九份文档与一份索引**（本文件）', '**七份已收录文档与一份索引**（另有一份指南筹备中）')
    def clean(match):
        name = match[1]
        if name in DOCUMENTS and name != 'README.md':
            return '《' + DOCUMENTS[name]['title'] + '》'
        return match[0]
    body = re.sub(r'`([^`\n]+?draft\.md)`', clean, body)
    body = re.sub(r'\[([^\]\n]+-draft\.md)\]\(', lambda m: '[' + DOCUMENTS[m[1]]['title'] + '](' if m[1] in DOCUMENTS else m[0],body)
    body = body.replace('### 2.5 `nml-migration-guide-v0.5-draft.md`','### 2.5 迁移指南（筹备中）')
    body = body.replace('全部已接受的修订  \n','全部已接受的修订<br>\n')
    return '---\n' + header + '---\n\n' + body.lstrip('\n')


def document_pages(doc):
    if isinstance(doc, str):
        doc = DOCUMENTS[doc]
    return doc.get('pages') or [doc['path']]


def catalog(target):
    with (target / 'redirects.csv').open('w', encoding='utf8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['old_file','old_fragment','new_url','new_fragment'])
        for name, rel in MAPPING.items():
            pages = [p for p in document_pages(name) if (target / p).exists()]
            if not pages:
                continue
            # Only the document's landing page owns the file-level redirect, so
            # multiple split pages do not compete for the same legacy filename.
            writer.writerow([name, '', route(rel), ''])
            seen = {}
            for page in pages:
                url = route(page)
                for title, anchor in re.findall(r'^#{2,4} (.+?) \{#([^}]+)\}', (target / page).read_text('utf8'), re.M):
                    original = next((t for t, value in ANCHORS.get(page, {}).items() if value == anchor), title)
                    key = github_slug(original)
                    count = seen.get(key, 0)
                    seen[key] = count + 1
                    writer.writerow([name, key + (f'-{count}' if count else ''), url, anchor])
    checksummed = [p for name in MAPPING for p in document_pages(name) if (target / p).exists()]
    (target / 'SHA256SUMS.txt').write_text(''.join(
        f'{hashlib.sha256((target / rel).read_bytes()).hexdigest()}  {rel}\n'
        for rel in checksummed), encoding='utf8', newline='\n')


def trim_programming_guide(body: str) -> str:
    """Drop custom-discretization sections; v0.5 spec site does not cover that profile."""
    body = re.sub(r'^### 11\.7 .*?(?=^---\s*\n+\s*## 第 12 章)', '', body, flags=re.M | re.S)
    body = re.sub(r'^## 第 15 章.*?(?=^---\s*\n+\s*## 第 17 章)', '', body, flags=re.M | re.S)
    body = re.sub(r'^### 19\.4 .*?(?=^### 19\.5 )', '', body, flags=re.M | re.S)
    body = body.replace('- 第 15 章　写自己的单元 `element`\n', '')
    body = body.replace('- 第 16 章　求积规则 `quadrature`\n', '')
    body = body.replace('第 19 章　工作流 `workflow` 与离散局部覆盖', '第 19 章　工作流 `workflow`')
    body = body.replace(
        '前三部分用的是现成资源。这一部分讲**这些资源本身怎么写**——当你需要的单元、求积规则、函数、算法、调度不在库里时，怎么造。',
        '前三部分用的是现成资源。这一部分讲函数库、算法与工作流这些核心语言资源的组织方式，以及它们如何配合完成建模与调度。')
    body = body.replace('省略时用单元 `q4` 的默认规则（见第 16 章）',
                        '省略时用单元 `q4` 的默认规则（资源目录见《标准库参考》）')
    body = body.replace('由 `element` 资源提供（第 15 章）',
                        '由 `element` 资源提供（资源目录见《标准库参考》）')
    return body


def migrate(source: Path, target: Path, *, partial=False):
    missing = [name for name in MAPPING if not (source / name).is_file()]
    if missing and not partial:
        raise FileNotFoundError(', '.join(missing))
    if target.exists() and any(target.iterdir()):
        raise ValueError('Use an empty staging directory')
    for name, rel in MAPPING.items():
        if name in missing:
            continue
        body = (source / name).read_text('utf8')
        body = re.sub(r'^---\n[\s\S]*?\n---\n?', '', body, count=1)
        if name == 'nml-programming-guide-v0.5-draft.md':
            body = trim_programming_guide(body)
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(name, add_ids(rewrite_links(body, rel), rel)), encoding='utf8', newline='\n')
    catalog(target)
    return [name for name in MAPPING if name not in missing]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("target")
    args = parser.parse_args()
    redirects = migrate(Path(args.source), Path(args.target))
    print(f"migrate: wrote {len(redirects)} files")
