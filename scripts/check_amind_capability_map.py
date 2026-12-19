#!/usr/bin/env python3
"""Validate source coverage metadata and local resource links; not semantic parity."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def markdown_sections(name, content):
    """Index source headings without counting code samples or Python comments."""
    if not name.endswith('.md'):
        return []
    sections = []
    fence = None
    for number, line in enumerate(content.decode('utf-8').splitlines(), 1):
        if fence:
            if re.fullmatch(r' {0,3}'+fence[0]+'{'+str(len(fence))+r',}\s*',line):
                fence = None
            continue
        opening = re.match(r' {0,3}(`{3,}|~{3,})',line)
        if opening:
            fence = opening.group(1)
            continue
        title = re.match(r' {0,3}#{1,6}[ \t]+(.+)',line)
        if title:
            sections.append({'line':number,'heading':title[1].strip()})
    return sections

def check(upstream=None, inventory=None):
    base=ROOT/'skills/amind-engineering/references'
    data=json.loads((inventory or base/'upstream-capabilities.json').read_text())
    entries=data['entries']; paths=[e['path'] for e in entries]
    if len(paths)!=len(set(paths)) or len(paths)!=data['source_file_count']: raise ValueError('source inventory mismatch')
    for entry in entries:
        if Path(entry['path']).is_absolute() or '..' in Path(entry['path']).parts: raise ValueError('unsafe upstream inventory path')
        if not entry['capability'] or not entry['evidence_level'] or not entry['resources']: raise ValueError('missing capability/evidence classification')
        if len(entry['sha256'])!=64 or any(c not in '0123456789abcdef' for c in entry['sha256']): raise ValueError('invalid source hash')
        for ref in entry['resources']:
            if not (base/ref).is_file(): raise ValueError('missing resource: '+ref)
        if upstream:
            content=(upstream/entry['path']).read_bytes()
            if hashlib.sha256(content).hexdigest()!=entry['sha256']: raise ValueError('source hash mismatch: '+entry['path'])
            if data.get('section_rule') and (len(content)!=entry['bytes'] or markdown_sections(entry['path'],content)!=entry['sections']):
                raise ValueError('section locator or byte count mismatch: '+entry['path'])
    if upstream:
        actual={p.relative_to(upstream).as_posix() for p in upstream.rglob('*') if p.is_file()}
        if actual!=set(paths): raise ValueError('upstream has unindexed or missing files')
    return {'source_commit':data['source_commit'],'reviewed_on':data['reviewed_on'],
            'source_files':len(entries),'section_locators':sum(len(e['sections']) for e in entries),
            'source_hashes_verified':bool(upstream),'meaning':'inventory and resource checks only; semantic/behavioral evidence is separate'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--upstream',type=Path)
    p.add_argument('--inventory',type=Path,help='Optional historical inventory; resource paths remain relative to skill references/')
    a=p.parse_args();print(json.dumps(check(a.upstream,a.inventory),indent=2))
