"""Bounded editorial capture for reviewed technical sources. No example code or task data."""
from __future__ import annotations

import copy
import gzip
import json
import re
import tempfile
from functools import lru_cache
from pathlib import Path

import amind_channels as channels
from refresh_amind_sources import ROOT, jb, normalize, put, putrows, rows, sha

BASE = 'amind-v1-increment-2026-12-22'
RELEASE = BASE+'-methods'
CONFIG = ROOT/'config/amind-refresh-2026-12-22-methods.json'
FORMAT = 'reviewed-public-excerpts-v1'
require = channels.require


@lru_cache(maxsize=1)
def policy():
    catalog = json.loads(CONFIG.read_text())
    methods = {m['url']:m for m in catalog['methods']}
    metadata = set(catalog['catalog_only'])
    require(len(methods)==len(catalog['methods']) and not methods.keys() & metadata, 'conflicting method scope')
    return methods, metadata


def route(kind, address, *, legacy=False, signals=''):
    """Keep the original ten decisions replayable. Unknown specialist entries need a passage review."""
    methods, metadata = policy()
    url = normalize(address)
    if url in metadata or (legacy and url in methods):
        return 'catalog_only'
    if url in methods:
        require(kind==methods[url]['channel'], 'unexpected method channel')
        return 'methods_only'
    if kind not in {'recipe','dataset','essay','release'}:
        return 'catalog_only'
    if not legacy and kind in {'recipe','dataset'}:
        description = url.rsplit('/',1)[-1]+' '+signals
        if re.search(r'(?i)(?:\b(?:SRE|cybersecurity|bioinformatics|biological|biochemistry|protein|toxin|genomics|'
                     r'vulnerability|malware|threat|incident|remediation)\b|site[ -]reliability|security[ -]review)',
                     description.replace('_',' ')):
            return 'review_required'
    return 'prose'


def project(raw, url):
    """Retain only reviewed native excerpts. Require exact text and byline on every refresh."""
    spec = policy()[0][url]
    nodes = channels.nodes(raw)
    text = channels.text
    if spec['channel']=='recipe':
        container, = (n for n in nodes if n.tag=='article')
        title = next(text(n) for n in nodes if n.tag=='h1')
        authors = list(dict.fromkeys(text(n).split('@')[0].strip() for n in nodes if n.tag=='div'
                       and n.attrs.get('class')=='flex items-center gap-4' and '@' in text(n)))
        days = {channels.iso(text(n)[13:]) for n in nodes if n.tag=='div' and
                re.fullmatch(r'Published on [A-Za-z]+ \d{1,2}, \d{4}',text(n))}
        require(authors==spec['authors'] and days=={spec['published_at']}, 'method author or date drift')
        nodes = list(container.walk())
    else:
        title, = (text(n) for n in nodes if n.tag=='h1' and text(n)==spec['title'])
    require(title==spec['title'], 'method title mismatch')
    lines = [text(n) for n in nodes if n.tag in {'li','p'} and
             not any(e.tag in {'pre','textarea','ul','ol','table','script','style'} for e in n.walk())]
    if spec['topic'].startswith('benchmark_'):
        versions = {s.split(' ')[0] for s in lines if re.match(r'^v\d+ \(\d{4}-\d\d\)',s)}
        require(versions=={'v11'}, 'review new benchmark edition before indexing')
    entries = []
    for excerpt in spec['excerpts']:
        locations = [(i,s) for i,s in enumerate(lines) if excerpt in s]
        require(len(locations)==1 and locations[0][1].count(excerpt)==1, 'missing or ambiguous reviewed excerpt '+url)
        i,s = locations[0]
        entries.append(dict(paragraph=i, paragraph_sha256=sha(s.encode()), start=s.index(excerpt), text=excerpt))
    require([e['paragraph_sha256'] for e in entries]==spec['paragraph_sha256'],
            'review the changed source context before reusing excerpts')
    return jb(dict(schema=FORMAT, url=url, title=title, authors=spec['authors'],
                   published_at=spec['published_at'], topic=spec['topic'], entries=entries))


def extract(projected, url):
    spec = policy()[0][url]
    obj = json.loads(projected)
    require(set(obj)=={'schema','url','title','authors','published_at','topic','entries'}, 'unexpected content')
    require(obj['schema']==FORMAT and obj['url']==url and
            all(obj[k]==spec[k] for k in ('title','authors','published_at','topic')), 'invalid excerpt attribution')
    require([r['text'] for r in obj['entries']]==spec['excerpts'], 'unreviewed material in selection')
    require([e['paragraph_sha256'] for e in obj['entries']]==spec['paragraph_sha256'],
            'unreviewed paragraph in selection')
    for entry in obj['entries']:
        require(set(entry)=={'paragraph','paragraph_sha256','start','text'}, 'unexpected excerpt fields')
        require(entry['paragraph']>=0 and entry['start']>=0 and
                re.fullmatch('[a-f0-9]{64}',entry['paragraph_sha256']), 'invalid source locator')
    day=spec['published_at']
    return dict(title=spec['title'], authors=spec['authors'], published_at=day,modified_at='',
                date_evidence=[dict(kind='native recipe publication date',value=day)] if day else [],
                declared_canonical_url=url, body_links=[], text='\n\n'.join(spec['excerpts']),extractor=FORMAT)


def save_projection(snapshot, url, payload, request):
    require(request['ok'] and request['requested_url']==url and normalize(request['final_url'])==url
            and request['raw_sha256']==sha(payload) and request['bytes']==len(payload), 'public capture mismatch')
    data = project(payload,url)
    digest = sha(data)
    path = 'sources/raw/'+digest+'.bin.gz'
    record = {**request,'source_representation':FORMAT,'http_body_sha256':request['raw_sha256'],
              'http_body_bytes':len(payload),'raw_path':path,'bytes':len(data),'raw_sha256':digest}
    put(snapshot.release/path, gzip.compress(data,mtime=0))
    put(snapshot.cache/(sha(url.encode())+'.json'),record)
    return data,record


def capture(snapshot,url):
    """Keep full HTTP captures transient, even for prefetched public pages."""
    key=sha(url.encode())+'.json'
    if (snapshot.cache/key).exists():
        raw,record=snapshot.request(url)
        if record.get('source_representation')==FORMAT:
            extract(raw,url)
            return raw,record
        # Do not leave raw HTML in the published sources when the Node fetcher was used.
        projected=save_projection(snapshot,url,raw,record)
        path=snapshot.release/'sources/raw'/(sha(raw)+'.bin.gz')
        if path.exists() and not any(json.loads(p.read_text()).get('raw_path')==record['raw_path']
                                     for p in snapshot.cache.glob('*.json')):
            path.unlink()
        return projected
    with tempfile.TemporaryDirectory() as tmp:
        client=copy.copy(snapshot)
        client.release=Path(tmp)
        client.sources=client.release/'sources'
        client.cache=client.sources/'requests'
        raw,record=client.request(url)
        return save_projection(snapshot,url,raw,record)


def discover(snapshot):
    """Only revisit the ten previous decisions. Preserve the full baseline for the next discovery diff."""
    dest=snapshot.release/'audits'
    base=snapshot.base/'audits'
    require(snapshot.base.name==BASE and snapshot.date=='2026-12-22', 'invalid supplement base')
    before=rows(base/'discovery-decisions.jsonl')
    selected=[r for r in before if r['disposition']=='catalog_metadata_only']
    methods,metadata=policy()
    require({r['url'] for r in selected}==methods.keys() | metadata, 'previous catalog scope mismatch')
    for key in ('configured-sources.json','source-checkpoints.json','discovery.jsonl'):
        put(dest/key,(base/key).read_bytes())
    prior=json.loads((base/'discovery-summary.json').read_text())
    put(dest/'discovery-summary.json',dict(prior,scope='Inherited catalog from '+BASE+'. Ten prior decisions reviewed.',
                                           inherited_from=BASE, rechecked_catalog_entries=len(selected)))
    put(dest/'method-policy.json',CONFIG.read_bytes())
    putrows(dest/'method-candidates.jsonl',selected)


def verify_supplement(release,base):
    from amind_source_recovery import cached
    root=release/'audits'
    require(base.name==BASE and (root/'method-policy.json').read_bytes()==CONFIG.read_bytes(), 'review plan changed')
    for name in ('source-checkpoints.json','configured-sources.json','discovery.jsonl'):
        require((root/name).read_bytes()==(base/'audits'/name).read_bytes(), 'inherited discovery drift')
    prior=[r for r in rows(base/'audits/discovery-decisions.jsonl') if r['disposition']=='catalog_metadata_only']
    require(rows(root/'method-candidates.jsonl')==prior, 'supplement is not bound to previous inventory')
    decisions=rows(root/'discovery-decisions.jsonl')
    methods,metadata=policy()
    require(len(decisions)==len(prior)==10 and {r['url'] for r in decisions}=={r['url'] for r in prior}, 'catalog drift')
    require({r['url'] for r in decisions if r['disposition']=='catalog_metadata_only'}==metadata, 'catalog exclusions')
    queue=rows(root/'collection-queue.jsonl')
    require(len(queue)==6 and {r['url'] for r in queue}==methods.keys(), 'method queue mismatch')
    require(all(r.get('capture_mode')=='methods_only' and 'disposition' not in r for r in queue), 'stale selection')
    require({r['url'] for r in decisions if r['disposition']=='selected_body_capture'}==methods.keys(),
            'selected methods mismatch')
    records=[json.loads(p.read_text()) for p in (release/'sources/records').glob('*.json')]
    require(len(records)==6 and {r['url'] for r in records}==methods.keys(), 'method records mismatch')
    require({p.stem for p in (release/'sources/requests').glob('*.json')}=={sha(u.encode()) for u in methods},
            'unexpected requests')
    require({str(p.relative_to(release)) for p in (release/'sources/raw').rglob('*') if p.is_file()}==
            {r['raw_path'] for r in records}, 'unexpected retained payload')
    for record in records:
        url=record['url']
        request=json.loads((release/'sources/requests'/(sha(url.encode())+'.json')).read_text())
        require(record['source_representation']==FORMAT and all(record[k]==v for k,v in request.items())
                and re.fullmatch('[0-9a-f]{64}',record['http_body_sha256']), 'unbound method request')
        fields=extract(cached(release,url),url)
        digest=sha(fields.pop('text').encode())
        fields.update(body_sha256=digest,text_path='sources/texts/'+digest+'.md')
        require(fields==record['extracted'], 'method projection mismatch')
