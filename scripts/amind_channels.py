"""Discovery and source-specific prose boundaries for the December 22 additions."""
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
import json
import re
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

from refresh_amind_sources import DOM, Node, normalize, sha

LEIKE = 'https://aligned.substack.com/'
HF = 'https://huggingface.co/datasets/Anthropic/'
ECON = HF + 'EconomicIndex'
COOK = 'https://platform.claude.com/cookbook/'
PLATFORM = 'https://platform.claude.com/docs/en/release-notes/overview'
CODE = 'https://code.claude.com/docs/en/changelog'
SOURCES = {
    'jan-leike-essays': LEIKE+'sitemap.xml',
    'anthropic-datasets': 'https://huggingface.co/api/datasets?author=Anthropic',
    'claude-cookbook': COOK,
    'claude-platform-material-changes': PLATFORM,
    'claude-code-material-changes': CODE,
}
LOGS = (PLATFORM, CODE)


def configured():
    for key, url in SOURCES.items():
        personal = key == 'jan-leike-essays'
        yield dict(id=key, url=url, method='sitemap' if personal else 'index',
                   lane='person' if personal else 'main', publisher='Jan Leike' if personal else 'Anthropic',
                   surface='material-changes-only' if url in LOGS else 'recurring-primary')


def nodes(raw):
    dom = DOM()
    dom.feed(raw.decode('utf-8'))
    return list(dom.root.walk())


def clean(s):
    return ' '.join(re.sub('[\ue000-\uf8ff\u200b\u00ad]', '', s).split())


def text(n):
    return clean(n.text())


def elements(n):
    return [c for c in n.children if isinstance(c, Node)]


def links(raw, url):
    return sorted({normalize(urljoin(url, n.attrs['href'])) for n in nodes(raw)
                   if n.tag == 'a' and n.attrs.get('href') and n.attrs['href'].startswith(('/', 'https://'))})


def iso(value):
    return datetime.strptime(value, '%B %d, %Y').date().isoformat()


def require(condition, message):
    if not condition:
        raise ValueError(message)


@lru_cache(maxsize=2)
def releases(url, raw):
    """One stable native fragment per date or CLI version. Ignore the navigation copy."""
    sections = {}
    def add(anchor, date, version, group):
        items = tuple(dict.fromkeys(text(n) for n in group.walk() if n.tag == 'li' and text(n)))
        require(anchor and anchor not in sections and items, 'ambiguous or empty release '+anchor)
        sections[anchor] = (iso(date), version, items)
    dom = nodes(raw)
    if url == PLATFORM:
        article, = (n for n in dom if n.tag == 'article' and n.attrs.get('id') == 'content-container')
        prose, = (n for n in article.walk() if 'docs-prose' in n.attrs.get('class','').split()
                  and any(c.tag == 'h3' for c in elements(n)))
        items = elements(prose)
        for i, heading in enumerate(items):
            if heading.tag == 'h3':
                require(i+1 < len(items) and items[i+1].tag == 'ul', 'missing dated API changes')
                add(heading.attrs['id'], text(heading), '', items[i+1])
    elif url == CODE:
        for block in dom:
            if block.tag != 'div' or 'update' not in block.attrs.get('class','').split():
                continue
            heading, group = elements(block)[:2]
            match = re.fullmatch(r'(\d+\.\d+\.\d+)\s*([A-Za-z]+ \d{1,2}, \d{4})', text(heading))
            require(match and match[1].replace('.', '-') == block.attrs['id'], 'unbound CLI release '+text(heading))
            add(block.attrs['id'], match[2], match[1], group)
    require(sections, 'missing release sections')
    return sections


# Material changes only. Each decision is local to a single native release bullet.
# A version header does not promote its other changes into the index.
CLI_RULES = {
    'migration': r'^Breaking change:|^Added retirement warnings for Claude',
    'result-format': r'earlier_results|structured_output missing|^Changed --output-format json|^Added (?:support for )?--json-schema',
    'agent-workflow': r'^Added research preview agent teams|^Added (?:support for )?(?:async subagents|background (?:agents|subagents)|subagent isolation|dynamic workflows|worktree isolation)',
    'versioned-contract': r'^(?:Added|Changed|Removed) (?:support for )?(?:the )?(?:--json-schema|--structured-output|--max-budget-usd|--output-format|--fallback-model|--max-turns|structured outputs?|automatic model fallback)\b|^Removed support for (?:Node|macOS|Windows|Linux)\b',
    'usage-accounting': r'^Changed /cost, .*--max-budget-usd|^(?:Added|Changed) --max-(?:budget-usd|turns)\b',
    'fallback': r'^Added fallbackModel setting|^Claude Code now switches to your configured --fallback-model',
    'managed-rollout': r'^(?:Added )?skills from MCP servers (?:(?:\(beta\))|are now generally available)|^Added (?:the )?disableDirectMcpSkills\b',
}
API_RULES = {
    'client-migration': r'^The TLS certificates for the Claude API|^The Claude API has started to reject|is now a legacy API|(?:retir(?:ing|ed)|deprecat(?:ed|ing)) (?:the )?(?:1M token|Build and Scale)|(?:SDK|tool|API|blocks).*(?:will no longer|no longer (?:accept|return)|will stop |will be removed|migrate|deprecat|replacing )',
    'enterprise-rollout': r'\bread:academy\b|versions and the served version|^(?:The )?Plugins API is out of beta|^Approved companies can now offer .*Enterprise Frontier Safeguards',
    'measurement': r'^OpenTelemetry export is out of beta|^API tracing now covers (?:compactions|the advisor tool)|^The Usage and Cost Analytics API can now break down|^You can now break down usage and cost|\b(?:evaluation tool|evaluation suite)\b',
    'agent-contract': r'\basync tools\b|permission policies to custom tools|\buser\.define_outcome\b|(?:launched|introducing|introduced) (?:Claude )?Managed Agents\b|\bmcp_tool_result\b|\bcompaction is now|^Tool use is out of beta',
    'api-compatibility': r'breaking change|no longer (?:requires? (?:the |a )?[\w-]+ beta header|supports? (?:the |a )?(?:legacy|deprecated))|new API version|deprecat(?:ing|ed|ion) (?:the )?(?:legacy |old |previous )?(?:model|Claude |API)|(?:model|Claude [^.!]{0,30}) (?:was |is |will be |has been )?retired',
    'model-transition': r'^We(?:.ve| have)? (?:announced the deprecation of|retired|deprecated|removed|launched|introduced|released) (?:the )?(?:fast mode for )?Claude (?:[123]|Opus|Sonnet|Haiku|Fable|Mythos)\b',
    'contract-transition': r'(?:hard cap on|deprecat(?:ed|ing) (?:the )?[^.]{0,45}\b(?:API|endpoint)|no longer (?:returns?|records?)|\bremoved support for\b|breaking changes?\b|\bprice reduction\b|\bpricing change|\bretirement of (?:the )?Claude)',
    'availability': r'(?:out of beta|generally available|general availability|now available).{0,65}(?:structured outputs?|prompt caching|tool use|message batches|token counting|context management|code execution|PDF support)|(?:structured outputs?|prompt caching|tool use|message batches|token counting|context management|code execution|PDF support).{0,55}(?:out of beta|generally available|general availability)',
}


def importance(url, line):
    rules = CLI_RULES if url == CODE else API_RULES
    return next((key for key, pattern in rules.items() if re.search(pattern, line, re.I)), '')


def material(url, items):
    return [(s, reason) for s in items if (reason := importance(url, s))]


def release_entries(url, raw, cutoff):
    found, audit = [], []
    for anchor, (day, version, items) in releases(url, raw).items():
        address = url+'#'+anchor
        chosen = material(url, items) if day <= cutoff else []
        audit.append(dict(url=address, publication=day, version=version, total=len(items),
                          selected=[{'sha256':sha(line.encode()), 'reason':reason} for line, reason in chosen]))
        if chosen:
            found.append(dict(url=address, lastmod=day, channel='release', native_publication_date=day,
                              section_sha256=sha(json.dumps(chosen, ensure_ascii=False).encode())))
    return found, audit


def dataset_links(raw):
    data = json.loads(raw)
    require(isinstance(data, list) and data and all(isinstance(x, dict) for x in data), 'empty dataset directory')
    return sorted({HF + name.split('/')[1] for record in data
                   if re.fullmatch(r'Anthropic/[A-Za-z0-9_.-]+', name := record['id'])})


def channel_entries(key, raw, cutoff, fetch, *, review_metadata=False):
    """Keep native catalog boundaries. fetch() retains receipts for dependent indexes."""
    url = SOURCES[key]
    if url in LOGS:
        return release_entries(url, raw, cutoff)
    if url == COOK:
        addresses = [s for s in links(raw, url) if re.fullmatch(re.escape(COOK)+r'[a-z0-9-]+', s)]
        kind = 'recipe'
    elif url.startswith(LEIKE):
        addresses = sorted({n.text for n in ET.fromstring(raw).iter() if n.tag.rsplit('}',1)[-1]=='loc'
                            and re.fullmatch(re.escape(LEIKE)+r'p/[a-z0-9-]+', n.text or '')})
        kind = 'essay'
    else:
        addresses = dataset_links(raw)
        require(ECON in addresses, 'Economic Index not found in Anthropic catalog')
        # Keep each release's documentation and the publisher's machine-readable file inventory.
        base = ECON+'/tree/main'
        folders = [x for x in links(fetch(base), base) if re.fullmatch(re.escape(base)+
                   r'/(?:v\d+(?:\.\d+)*|release_\d{4}_\d{2}_\d{2}|labor_market_impacts|robot_exposure)',x)]
        require(folders, 'no Economic Index releases')
        for folder in folders:
            directory = links(fetch(folder), folder)
            docs = [x for x in directory if x.startswith(folder.replace('/tree/', '/blob/')+'/')
                    and x.endswith(('/README.md', '/data_documentation.md'))]
            require(docs, 'missing release documentation '+folder)
            addresses.extend(docs)
            if folder.rsplit('/',1)[1].startswith('v'):
                manifest = folder.replace('/tree/','/resolve/')+'/manifest.json'
                require(manifest in directory or manifest+'?download=true' in directory, 'missing version manifest')
                verify_economic_manifest(fetch(manifest), fetch(folder.replace('/tree/','/raw/')+'/README.md'))
        kind = 'dataset'
    require(addresses, 'empty channel '+key)
    entries=[dict(url=x, lastmod='', channel=kind) for x in sorted(set(addresses))]
    if review_metadata and kind=='recipe':
        titles={normalize(urljoin(url,n.attrs['href'])):n.attrs.get('aria-label') or text(n)
                for n in nodes(raw) if n.tag=='a' and n.attrs.get('href')}
        for item in entries:
            item['review_signals']=titles.get(item['url'],'')[:256]
    if review_metadata and kind=='dataset':
        tags={HF+r['id'].split('/')[-1]:' '.join(r.get('tags') or []) for r in json.loads(raw)}
        for item in entries:
            item['review_signals']=tags.get(item['url'],'')
    return entries, []


def verify_economic_manifest(raw, readme):
    m = json.loads(raw)
    date = datetime.strptime(m['data_through'], '%Y-%m-%d')
    require(date.strftime('%Y-%m') == m['release'], 'observation month mismatch')
    require(sha(readme) == m['files']['README.md']['sha256'], 'economic schema drift')
    require(set(m['primary_key']) <= m['schema'].keys(), 'unknown economic dimensions')
    for name in ('claude_ai.csv','1p_api.csv','claude_code.csv'):
        detail = m['files'][name]
        require(re.fullmatch('[0-9a-f]{64}',detail['sha256']) and type(detail['rows']) is int
                and detail['rows'] > 0, 'bad dataset file description')
    return m


def retained(kind, address, *, legacy=False):
    from amind_methods import route
    return route(kind,address,legacy=legacy) in ('methods_only','prose')


def prose(container, *, tables=False):
    """Only native editorial paragraphs, headings and lists. Omit cell output, code and navigation."""
    result = []
    for node in elements(container):
        if node.tag in {'h1','h2','h3','h4','h5','h6'}:
            label = text(node)
            if label.casefold() in {'bibtex','bibtex citation','citation','references','contact','acknowledgments'}:
                break
            if label:
                result.append('## '+label)
        elif node.tag == 'p':
            line = text(node)
            if not line or re.search(r'^(Thanks for reading|Subscribe|Share$|View on GitHub|!pip |%pip |import [a-z_]+$)',line):
                continue
            if any(n.tag in {'pre','script','style','textarea','button'} for n in node.walk()):
                continue
            result.append(line)
        elif node.tag in ('ul','ol'):
            for li in elements(node):
                if li.tag == 'li' and not any(n.tag in {'pre','script','textarea'} for n in li.walk()):
                    line = text(li)
                    if line and not re.fullmatch(r'https?://\S+',line):
                        result.append(line)
        elif tables and node.tag in ('table','div'):
            for row in node.walk():
                if row.tag != 'tr':
                    continue
                cells = [text(cell) for cell in elements(row) if cell.tag=='td']
                if len(cells) >= 2 and len(cells[-1]) >= 26:
                    result.append(' — '.join(cells))
    return '\n\n'.join(result).strip()


def article(raw, item):
    url, kind = item['url'], item['channel']
    canonical=normalize(url)
    from amind_methods import extract, route
    mode=route(kind,canonical,legacy=item.get('legacy_policy',False),signals=item.get('review_signals',''))
    if mode=='methods_only':
        require(item.get('capture_mode')==mode, 'method-only source requires bounded selection')
        return extract(raw,canonical)
    require(mode=='prose', 'non-editorial item')
    authors = []
    day = ''
    if kind == 'release':
        root, anchor = canonical.split('#',1)
        day, version, items = releases(root,raw)[anchor]
        chosen = material(root,items)
        digest = sha(json.dumps(chosen,ensure_ascii=False).encode())
        require(chosen and item['section_sha256']==digest and day==item['native_publication_date'],
                'release selection drift')
        title = ('Claude Code '+version if version else 'Claude Platform')+' release notes, '+day
        content = '## '+title+'\n\n'+'\n\n'.join(s for s,_ in chosen)
    else:
        ns = nodes(raw)
        if kind == 'essay':
            require(re.fullmatch(re.escape(LEIKE)+r'p/[a-z0-9-]+',canonical), 'unexpected essay site')
            post, = [n for n in ns if n.tag=='article']
            title = next(text(n) for n in post.walk() if n.tag=='h1')
            date = next(n for n in post.walk() if n.tag=='time' and n.attrs.get('datetime'))
            day = datetime.strptime(text(date),'%b %d, %Y').date().isoformat()
            require(day == date.attrs['datetime'][:10], 'ambiguous signed post date')
            require(any(n.tag=='a' and text(n)=='Jan Leike' for n in post.walk()), 'missing Leike byline')
            authors = ['Jan Leike']
            body, = [n for n in post.walk() if {'body','markup'} <= set(n.attrs.get('class','').split())]
            content = prose(body)
        elif kind == 'recipe':
            require(re.fullmatch(re.escape(COOK)+r'[a-z0-9-]+',canonical), 'unexpected cookbook site')
            body, = [n for n in ns if n.tag=='article']
            title = next(text(n) for n in ns if n.tag=='h1')
            days = {iso(text(n)[13:]) for n in ns if n.tag=='div' and
                    re.fullmatch(r'Published on [A-Za-z]+ \d{1,2}, \d{4}',text(n))}
            day, = days
            authors = list(dict.fromkeys(text(n).split('@')[0].strip() for n in ns if n.tag=='div' and
                           n.attrs.get('class')=='flex items-center gap-4' and '@' in text(n)))
            require(authors and all(authors), 'missing cookbook credits')
            content = prose(body)
            summary = next((clean(n.attrs['content']) for n in ns if n.tag=='meta'
                            and n.attrs.get('name')=='description' and n.attrs.get('content')), '')
            if summary and summary not in content:
                content = summary+'\n\n'+content
        else:
            require(kind=='dataset' and canonical.startswith(HF), 'unexpected dataset site')
            body, = [n for n in ns if 'hf-sanitized' in n.attrs.get('class','').split()]
            title = 'Anthropic dataset — '+canonical[len(HF):].replace('/blob/main/', ' / ')
            content = prose(body,tables=True)
        require(title and content, 'empty channel text')
    return dict(title=title, authors=authors, published_at=day, modified_at='',
                date_evidence=[{'kind':'native '+kind+' publication date','value':day}] if day else [],
                declared_canonical_url=canonical,body_links=[],text=content,extractor='amind-'+kind+'-v1')


def channel_report(release):
    """Replay discovery, editorial selection, native dates and exact text, offline."""
    from amind_source_recovery import cached
    from refresh_amind_sources import rows
    audits = release / 'audits'
    day = release.name[-10:]
    configured_by_id = {r['id']: r for r in json.loads((audits/'configured-sources.json').read_text())}
    decisions = {r['url']:r for r in rows(audits/'discovery-decisions.jsonl') if r.get('channel')}
    queued = [r for r in rows(audits/'collection-queue.jsonl') if r.get('channel')]
    records = {}
    for path in (release/'sources/records').glob('*.json'):
        row = json.loads(path.read_text())
        if row.get('channel'):
            require(row.get('ok') and row['url'] not in records, 'failed or duplicate item')
            records[row['url']] = row
    result = {}
    @lru_cache(maxsize=4)
    def fetch(url):
        return cached(release, url)

    for expected in configured():
        key, root = expected['id'], expected['url']
        require(configured_by_id[key] == expected, 'changed catalog source '+key)
        from amind_methods import BASE, route
        legacy = release.name==BASE
        entries, audit = channel_entries(key, fetch(root), day, fetch, review_metadata=not legacy)
        info = dict(url=root, mode=expected['surface'], collected=0, metadata_only=[])
        if audit:
            require(audit == rows(audits/(key+'.jsonl')), 'changed bullet selection '+key)
            info.update(sections=len(audit), bullets=sum(r['total'] for r in audit),
                        material_bullets=sum(len(r['selected']) for r in audit))
        else:
            info['discovered'] = len(entries)
        for item in entries:
            url = item['url']
            decision = decisions.pop(url)
            require(key in decision['sources'] and decision['channel']==item['channel'], 'unbound channel URL')
            mode=route(item['channel'],url,legacy=legacy,signals=item.get('review_signals',''))
            if mode in ('catalog_only','review_required'):
                disposition='catalog_metadata_only' if mode=='catalog_only' else 'pending_method_review'
                require(decision['disposition']==disposition, 'out-of-scope item')
                info['metadata_only'].append(url)
                continue
            row = records.pop(url)
            require(decision['disposition']=='selected_body_capture' and
                    all(row[k]==v for k,v in item.items()), 'changed channel record '+url)
            payload = fetch(url.split('#',1)[0])
            require(sha(payload)==row['raw_sha256'], 'channel body mismatch')
            fields = article(payload,dict(item,legacy_policy=legacy,capture_mode=mode))
            digest = sha(fields.pop('text').encode())
            fields.update(body_sha256=digest, text_path='sources/texts/'+digest+'.md')
            require(fields==row['extracted'] and sha((release/fields['text_path']).read_bytes())==digest,
                    'editorial extraction drift '+url)
            info['collected'] += 1
        result[key] = info
    require(not records and not decisions and len(queued)==sum(x['collected'] for x in result.values()),
            'unreconciled channel records')
    return result
