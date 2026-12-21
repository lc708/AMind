"""Replay archived response bodies and verify publication records against their PDFs."""
from __future__ import annotations

from datetime import datetime
import gzip
import json
import re
import unicodedata

from refresh_amind_sources import DOM, normalize, sha

UK = 'https://www.anthropic.com/uk-government-internal-ai-safety-policy-response'
ACL = 'https://aclanthology.org/2021.emnlp-main.478/'
JMLR = 'https://jmlr.org/papers/v23/20-1111.html'
NOTES = 'https://smaeland.github.io/reference-manager/pdfs/ContemporaryMLforPhysicists.pdf'
LETTER = 'https://cdn.sanity.io/files/4zrzovbb/website/6a3b14a98a781a6b69b9a3c5b65da26a44ecddc6.pdf'
SCHOLAR = 'https://scholar.google.com/citations?hl=en&user=KNr3vb4AAAAJ'
CHANGELOG = 'https://claude.com/changelog'


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def nodes(raw):
    dom = DOM()
    dom.feed(raw.decode('utf-8', errors='replace'))
    return list(dom.root.walk())


def archive_bodies(release):
    """Preserve failed live requests independently of verifiable older bytes."""
    items = json.loads((release/'sources/archive-index.json').read_text())
    require(len(items) == 10 and len({r['raw_sha256'] for r in items}) == 10,
            'expected one parent and nine distinct archived responses')
    result = {}
    for r in items:
        url = r['url']
        digest = r['raw_sha256']
        require(re.fullmatch('[a-f0-9]{64}', digest) and r['raw_path'] == f'sources/raw/{digest}.bin.gz',
                'invalid archive path')
        raw = gzip.decompress((release/r['raw_path']).read_bytes())
        require(sha(raw) == digest and len(raw) == r['bytes'] and r['status'] == 200, 'archive hash mismatch')
        canonical = [n.attrs.get('href') for n in nodes(raw) if n.tag == 'link' and n.attrs.get('rel') == 'canonical']
        require(canonical == [url] and url not in result, 'wrong or duplicate archived canonical')
        stamp = datetime.fromisoformat(r['archived_at'])
        require(stamp.utcoffset() is not None and not stamp.utcoffset(), 'expected UTC archive timestamp')
        if url == UK:
            warc = r['warc']
            key = warc['compressed_sha256']
            require(re.fullmatch('[a-f0-9]{64}', key), 'invalid WARC id')
            packed = (release/'sources'/f'parent-{key}.warc.gz').read_bytes()
            unpacked = gzip.decompress(packed)
            require(sha(packed) == key and sha(unpacked) == warc['uncompressed_sha256']
                    and raw in unpacked and ('WARC-Target-URI: '+url).encode() in unpacked
                    and ('WARC-Date: '+r['archived_at'].replace('+00:00', 'Z')).encode() in unpacked
                    and r['provider'] == 'commoncrawl', 'parent archive binding failed')
        else:
            replay = 'https://web.archive.org/web/'+stamp.strftime('%Y%m%d%H%M%S')+'id_/'+url
            require(url.startswith(UK+'/') and r['provider'] == 'wayback' and replay == r['archive_url'],
                    'unbound child archive')
        result[url] = (raw, r)
    require(UK in result, 'missing response directory')
    links = {n.attrs.get('href', '') for n in nodes(result[UK][0]) if n.tag == 'a'}
    require({url for url in result if url != UK} == {url for url in links if url.startswith(UK+'/')},
            'children do not match archived policy directory')
    return result


def archived_request(archives, item):
    raw, r = archives[item['url']]
    require(r['raw_sha256'] == item['archive_sha256'], 'wrong historical capture')
    return raw, dict(requested_url=r['url'], final_url=r['url'], raw_sha256=r['raw_sha256'],
        raw_path=r['raw_path'], bytes=r['bytes'], ok=True, completed_at=r['archived_at'],
        http_status=r['status'], transport=r['provider'], archive_url=r['archive_url'],
        source_representation='archived_http_body', historical_record_id=r['original_record_id'])


def compact(text):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', text).lower())


def academic_article(raw, item, pdf):
    """Use the author abstract as the claim boundary. Preserve the full paper as source evidence."""
    import pymupdf
    url = item['url']
    require(sha(pdf) == item['pdf_sha256'] and pdf.startswith(b'%PDF'), 'wrong paper or missing PDF')
    parts = nodes(raw)
    abstracts = [n for n in parts if set((n.attrs.get('class') or '').split()) & {'abstract', 'acl-abstract'}
                 or n.attrs.get('id') == 'abstract']
    require(len(abstracts) == 1, 'missing or ambiguous author abstract')
    abstract = re.sub(r'^Abstract:?\s*', '', abstracts[0].text().strip())
    abstract = re.sub(r'\s+', ' ', abstract)
    for node in abstracts[0].walk():
        if node.tag == 'a' and node.text() == 'this http URL' and node.attrs['href'] == 'http://Claude.ai':
            abstract = abstract.replace(node.text(), 'Claude.ai')
    with pymupdf.open(stream=pdf, filetype='pdf') as doc:
        front = doc[0].get_text() + doc[1].get_text()
        pages = len(doc)
    if url.startswith('https://arxiv.org/abs/'):
        def meta(k):
            return [n.attrs['content'] for n in parts if n.tag == 'meta' and n.attrs.get('name') == 'citation_'+k]
        title, = meta('title')
        authors = meta('author')
        require('Kaplan, Jared' in authors and meta('pdf_url') == [item['academic_pdf']], 'wrong paper byline or URL')
        number = url.rsplit('/', 1)[1]
        version = str(item['arxiv_version'])
        match = re.search(r'\[v(\d+)\]</strong>\s*\w+, ([^<]*?) UTC', raw.decode())
        require(match and match[1] == version and
                datetime.strptime(match[2], '%d %b %Y %H:%M:%S').date().isoformat() == item['publication_date']
                and item['date_source'] == url+'v'+version and 'arXiv:'+number+'v'+version in re.sub(r'\s+', '', front),
                'unconfirmed paper edition or submission date')
    elif url == ACL:
        title = 'Data and Parameter Scaling Laws for Neural Machine Translation'
        authors = ['Mitchell A Gordon', 'Kevin Duh', 'Jared Kaplan']
    elif url == JMLR:
        title = 'Scaling Laws from the Data Manifold Dimension'
        authors = ['Utkarsh Sharma', 'Jared Kaplan']
    else:
        raise ValueError('unknown bibliography source')
    require(compact(title) in compact(front) and 'jaredkaplan' in compact(front)
            and len(abstract) > 180 and compact(abstract)[:55] in compact(front),
            'article title, author or abstract does not match the PDF')
    return dict(title=title, authors=authors, published_at='', modified_at='', date_evidence=[],
                declared_canonical_url=url, body_links=[], text='## '+title+'\n\n'+abstract,
                extractor='author-abstract-with-manuscript-v1', manuscript_pages=pages,
                manuscript_sha256=item['pdf_sha256'], manuscript_url=item['academic_pdf'])


def archived_links(extracted, original, baseline):
    """Resolve retired attachment paths by document identity without asserting a redirect."""
    for link in extracted['body_links']:
        replacement = original.get(link['url'])
        if not replacement:
            continue
        old = baseline.get(normalize(replacement['url']))
        require(old and old['analysis_unit_id'] == replacement['unit_id']
                and old['raw_sha256'] == replacement['raw_sha256']
                and link['anchor_text'] in replacement['anchors'], 'unverified historical attachment')
        link.update(archived_url=link['url'], url=replacement['url'],
                    alternate_sha256=old['raw_sha256'], alternate_unit_id=old['analysis_unit_id'])


def cached(release, url):
    rec = json.loads((release/'sources/requests'/(sha(url.encode())+'.json')).read_text())
    require(rec['requested_url'] == url and rec['ok'], 'missing direct source '+url)
    require(rec['raw_path']=='sources/raw/'+rec['raw_sha256']+'.bin.gz', 'invalid raw capture path')
    payload = gzip.decompress((release/rec['raw_path']).read_bytes())
    require(sha(payload)==rec['raw_sha256'], 'source digest changed')
    return payload


def verify_senate(proof, base, units):
    unit = units[proof['retained_unit']]
    require(unit['canonical']==proof['retained_url'] and unit['authors']==[proof['signature']]
            and unit['published_at']==proof['document_date']=='2023-07-25', 'testimony metadata drift')
    with gzip.open(base/'data/passages.jsonl.gz') as f:
        pp = [p for p in map(json.loads, f) if p['analysis_unit_id']==proof['retained_unit']]
    body = re.sub('[^0-9a-z]','',unicodedata.normalize('NFKC',' '.join(
        p['text'] for p in sorted(pp,key=lambda p:p['passage_sequence']))).lower())
    matches = proof['line_matches']
    require(len(matches)==193 and {r['page'] for r in matches}==set(range(1,7)), 'incomplete testimony coverage')
    for row in matches:
        i,n = row['start'],row['length']
        require(i>=0 and n>=15 and i+n<=len(body) and sha(body[i:i+n].encode())==row['sha256'],
                'Senate line missing from retained GovInfo testimony')


def recovery_report(release, base):
    """Reconcile alternative evidence without advancing failed direct-source clocks."""
    from refresh_amind_sources import rows
    read = lambda path: json.loads(path.read_text())
    audits = release/'audits'
    direct = rows(audits/'source-fetches.jsonl')
    prior = read(base/'audits/prior-gaps.json')['source_outcomes']
    ledger = read(audits/'source-checkpoints.json')
    result = {}
    for key, group in prior.items():
        attempts = [r for r in direct if r['source_id']==key]
        failed = {r['requested_url']:r.get('http_status') or r.get('error') for r in attempts if not r['ok']}
        require(failed.keys()=={r['url'] for r in group['failed']} and
                ledger[key]['last_success_at']==group['last_success'], 'direct result changed, re-review '+key)
        result[key] = dict(failed_urls=failed, direct_requests=len(attempts),
                           prior_success_preserved=ledger[key]['last_success_at'])
    units = {u['analysis_unit_id']:u for u in rows(base/'data/analysis-units.jsonl.gz')}
    new = {u['analysis_unit_id']:u for u in rows(release/'delta/analysis-units.jsonl.gz')}
    decisions = {r['url']:r for r in rows(release/'delta/source-decisions.jsonl')}
    records = {r['url']:r for p in (release/'sources/records').glob('*.json') for r in [read(p)]}
    primary = read(audits/'public-record-checks.json')
    verify_senate(primary['testimony'],base,units)
    require(primary['testimony']['senate_url'] in result['dario-verified-written-seeds']['failed_urls'],
            'unexpected testimony URL')
    result['dario-verified-written-seeds'].update(outcome='matched_existing_government_text',
        analysis_unit_id=primary['testimony']['retained_unit'], matched_lines=193,
        official_text=primary['testimony']['retained_url'])
    home = 'https://darioamodei.com/'
    urls = {n.attrs.get('href','') for n in nodes(cached(release,home)) if n.tag=='a'}
    articles = {home.rstrip('/')+path for path in {
        x.removeprefix(home.rstrip('/')) for x in urls} if re.match(r'^/(essay|post)/',path)}
    site = set(re.findall(r'<loc>(https://darioamodei.com/(?:post|essay)/[^<]+)',cached(release,home+'sitemap.xml').decode()))
    require(articles==site and len(site)==7, 'homepage and sitemap disagree')
    for key, urlset in [('dario-archive',site),('dario-verified-written-seeds',
                        {r['requested_url'] for r in direct if r['source_id']=='dario-verified-written-seeds' and r['ok']})]:
        require(all(decisions[u]['prior_analysis_unit_id'] in units and decisions[u]['disposition']
                in ('unchanged_body','editorial_or_template_change') for u in urlset), 'unverified author body')
        result[key]['reviewed_works'] = {u:decisions[u]['prior_analysis_unit_id'] for u in sorted(urlset)}
    require(any(x['url']==LETTER for u in site for x in records[u]['extracted']['body_links'])
            and decisions[LETTER]['analysis_unit_id'] in new, 'missing linked letter')
    result['dario-archive'].update(outcome='reconciled_home_and_sitemap', checked=[home,home+'sitemap.xml'],
        additional_signed_letter=decisions[LETTER]['analysis_unit_id'])
    archives = archive_bodies(release)
    responses, attachments = {}, {}
    for url, (raw, meta) in archives.items():
        if url==UK:
            continue
        child = new[decisions[url]['analysis_unit_id']]
        require(child['raw_sha256']==sha(raw) and not child['published_at'] and
                child['observed_at']==meta['archived_at'], 'unbound response')
        original = 'https://www.anthropic.com/'+url.split('/')[-1]
        responses[original] = dict(canonical=url, archive=meta['archive_url'], analysis_unit_id=child['analysis_unit_id'])
        for link in records[url]['extracted']['body_links']:
            if link.get('archived_url'):
                uid = link['alternate_unit_id']
                require(units[uid]['raw_sha256']==sha(cached(release,link['url']))==link['alternate_sha256'],
                        'retired link replacement changed')
                attachments[link['archived_url']] = dict(verified_carrier=link['url'], retained_unit=uid)
    group = result['anthropic-historical-policy-seeds']
    require(set(responses)|{UK}==set(group['failed_urls']) and len(attachments)==2, 'incomplete policy recovery')
    group.update(outcome='recovered_historical_editions', archived_directory=UK, responses=responses,
                 confirmed_alternate_attachments=attachments)
    profile = 'https://substack.com/@anthropicnotebook'
    origin = 'https://notebook.anthropic.com/'
    last = release.parent/'amind-v1-increment-2026-10-30'
    prior_page = cached(last, origin).decode().replace('\\"','"')
    current = cached(release,profile).decode().replace('\\"','"')
    require('"author_id":401156501' in prior_page and '"subdomain":"antnotebook"' in prior_page
            and '"id":401156501,"name":"Anthropic Notebook","handle":"anthropicnotebook"' in current
            and '"hasPosts":false' in current, 'Notebook identity or public activity changed')
    old_map = sorted(re.findall(r'<loc>([^<]+)</loc>',cached(last,origin+'sitemap.xml').decode()))
    require(old_map==[origin+'about',origin+'archive'], 'prior Notebook sitemap drift')
    for key in ('anthropic-notebook-current','anthropic-notebook-home','anthropic-notebook-sitemap'):
        result[key].update(outcome='partial_public_profile_only', public_profile=profile, author_id=401156501,
            prior_sitemap=old_map, profile_has_posts=False,
            limit='A public account with no visible posts cannot certify the current publication archive or feed.')
    cv = primary['kaplan']
    require(cv['linked_publication_directory']==SCHOLAR and cv['profile'] in result['jared-kaplan-publications']['failed_urls']
            and cv['pdf_url'] in result['jared-kaplan-official-seeds']['failed_urls']
            and len(set(cv['publication_ids_descending']))==46, 'unbound JHU bibliography')
    result['jared-kaplan-official-seeds'].update(outcome='public_reader_metadata_only',
        source='public-record-checks.json', numbered_bibliography=46, profile=cv['profile'], cv=cv['pdf_url'],
        limit='Independent public reader. Local HTTP requests returned 403. Do not claim original binary capture.')
    catalog = {}
    for start in (0,100):
        url=SCHOLAR+f'&cstart={start}&pagesize=100'
        html=cached(release,url).decode('latin1')
        require('Jared Kaplan - Google Scholar' in html,'wrong Scholar profile')
        catalog[url]=len(re.findall('class="gsc_a_at"',html))
    papers = {}
    for url,r in records.items():
        if not r.get('academic_pdf'):
            continue
        uid=decisions[url]['analysis_unit_id']
        require('Kaplan' in str(new[uid]['authors']) and len(new[uid]['authors'])>1
                and sha(cached(release,r['academic_pdf']))==r['pdf_sha256']
                and sha(cached(release,url))==new[uid]['raw_sha256'], 'unverified joint paper')
        papers[url]=dict(analysis_unit_id=uid,manuscript=r['academic_pdf'],pdf_sha256=r['pdf_sha256'],
                         version=r.get('arxiv_version'),edition_date=new[uid]['published_at'])
    require(len(papers)==12 and decisions[NOTES]['analysis_unit_id'] in new, 'incomplete paper inventory')
    result['jared-kaplan-publications'].update(outcome='reconciled_selected_ai_works',directory_rows=catalog,
        papers=papers,lecture_notes_mirror=NOTES,lecture_notes_id=decisions[NOTES]['analysis_unit_id'],
        limit='Bibliography includes duplicates, namesakes and physics research. Author abstracts are indexed with PDF checks. Related editions are not independent evidence.')
    return dict(baseline=base.name, original_entry_points=len(result),
                unique_failed_urls=len(set().union(*(set(r['failed_urls']) for r in result.values()))),
                direct_attempts='source-fetches.jsonl', outcomes=result)
