"""Snapshot public documentation and index private Postman metadata without copying secrets."""
from __future__ import annotations
import argparse, hashlib, json, re, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
KNOW = ROOT / 'knowledge'

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

def template(value):
    """Keep routing structure, remove concrete customer/contact identifiers."""
    if not isinstance(value, str):
        return value
    value = re.sub(r'(?i)(authorization|access_token|token|secret|password|api_key)=([^&\s]+)', r'\1={{REDACTED}}', value)
    value = re.sub(r'\b[\w.+-]+@(?!(?:[\w.-]*\.)?(?:msging\.net|blip\.ai)\b)[\w.-]+\.[a-zA-Z]{2,}', '{{email}}', value)
    value = re.sub(r'(?<![\w{])\d{8,}(?:\.logs)?(?=@|%40|[/?&]|$)', '{{identity_or_id}}', value)
    value = re.sub(r'\b[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\b', '{{uuid}}', value)
    value = re.sub(r'(?<=/tenants/)[^/?]+', '{{tenant}}', value)
    return value

def shape(value):
    if isinstance(value, dict): return {k: shape(v) for k,v in value.items()}
    if isinstance(value, list): return [shape(v) for v in value[:2]]
    if isinstance(value, str): return value if re.fullmatch(r'\{\{[^{}]+\}\}', value) else '<string>'
    if isinstance(value, bool): return '<boolean>'
    if isinstance(value, (int,float)): return '<number>'
    return None

def items(data, parts=()):
    for index, item in enumerate(data):
        path = (*parts, item.get('name', str(index)))
        if 'item' in item: yield from items(item['item'], path)
        elif 'request' in item: yield path, item['request']

def parse_body(raw):
    try: return json.loads(raw), 'json'
    except (json.JSONDecodeError, TypeError):
        # Postman supports unquoted substitution values that are not valid JSON yet.
        fixed = re.sub(r'(?<=:)\s*(\{\{[^{}]+\}\})(?=\s*[,}])', r' "\1"', raw or '')
        try: return json.loads(fixed), 'postman-placeholder'
        except json.JSONDecodeError: return {}, 'unparsed'

def risk(body, http_method, endpoint):
    uri = str(body.get('uri', '')).lower()
    if any(x in uri for x in ['/publish', '/install', '/campaign', '/dispatch']): return 'mutation'
    if http_method.upper() == 'GET' and not uri: return 'review'
    if body.get('method') == 'get' and endpoint.endswith('/commands'): return 'read-candidate'
    return 'mutation' if body.get('method') in ['set','merge','delete'] or endpoint.endswith(('/messages','/notifications')) else 'review'

def postman():
    source = ROOT / 'Docs' / 'Blip.postman_collection.json'
    blob = source.read_bytes()
    data = json.loads(blob.decode('utf-8-sig'))
    rows, literals = [], 0
    for i, (parts, req) in enumerate(items(data.get('item',[])), 1):
        url = req.get('url', '')
        rawurl = url.get('raw','') if isinstance(url,dict) else url
        body, parsed = parse_body(req.get('body',{}).get('raw',''))
        if not isinstance(body, dict): body, parsed = {}, 'non-object'
        literals += sum(1 for h in req.get('header',[]) if h.get('key','').lower() == 'authorization' and '{{' not in h.get('value',''))
        row = {'id':f'pm-{i:03}', 'name':' / '.join(parts), 'source':'user-postman',
               'status':'provided-working-by-user; not-revalidated', 'http_method':req.get('method'),
               'endpoint':template(rawurl), 'method':body.get('method'), 'to':template(body.get('to')),
               'uri':template(body.get('uri')), 'type':template(body.get('type')), 'body_parse':parsed,
               'risk':risk(body, req.get('method',''),rawurl), 'auth':'runtime-only; never copied',
               'resource_shape':shape(body.get('resource')), 'content_shape':shape(body.get('content'))}
        rows.append(row)
        write_json(KNOW/'postman'/'requests'/f'{row["id"]}.json', row)
    write_json(KNOW/'postman'/'index.json', rows)
    write_json(KNOW/'postman'/'manifest.json',{'source':str(source.relative_to(ROOT)), 'sha256':hashlib.sha256(blob).hexdigest(),'count':len(rows),'literal_auth_header_count':literals,'generated_at':datetime.now(timezone.utc).isoformat(),'policy':'No header values, scripts, responses or literal resource values copied.'})
    return rows

def documentation(refresh=False):
    raw = KNOW/'raw'/'docs.blip.ai.html'
    raw.parent.mkdir(parents=True, exist_ok=True)
    if refresh or not raw.exists():
        r=requests.get('https://docs.blip.ai/',timeout=60); r.raise_for_status(); raw.write_bytes(r.content)
    soup=BeautifulSoup(raw.read_bytes(),'html.parser')
    content=soup.select_one('.content') or soup.body
    for el in content.select('script,style'): el.decompose()
    # Syntax-highlighted spans must be concatenated without injecting spaces.
    for pre in content.find_all('pre'):
        language=next((x for x in pre.get('class',[]) if x!='highlight'),'text')
        pre.replace_with(soup.new_string('\n```'+language+'\n'+pre.get_text('',strip=False).strip()+'\n```\n'))
    headings=content.find_all(re.compile('^h[1-4]$'))
    rows=[]; hierarchy=[]
    for i,h in enumerate(headings):
        level=int(h.name[1]); anchor=h.get('id') or f'section-{i}'
        title=h.get_text(' ',strip=True)
        while hierarchy and hierarchy[-1][0]>=level: hierarchy.pop()
        hierarchy.append((level,title))
        chunks=[]
        for sib in h.next_siblings:
            if getattr(sib,'name',None) and re.match('^h[1-4]$',sib.name): break
            if getattr(sib,'name',None):
                if sib.name=='pre': chunks.append('```\n'+sib.get_text('',strip=False).strip()+'\n```')
                else: chunks.append(sib.get_text(' ',strip=True))
            elif str(sib).strip(): chunks.append(str(sib).strip())
        text='\n\n'.join(c for c in chunks if c)
        filename=f'{i+1:03}-{re.sub(r"[^a-z0-9-]+","-",anchor.lower())[:95]}.md'
        rel=Path('knowledge/docs/sections')/filename
        (ROOT/rel).parent.mkdir(parents=True,exist_ok=True)
        (ROOT/rel).write_text(f'# {title}\n\nSource: https://docs.blip.ai/#{anchor}\n\nPath: '+ ' > '.join(t for _,t in hierarchy)+'\n\n'+text+'\n',encoding='utf-8')
        rows.append({'id':f'doc-{i+1:03}','title':title,'path':' > '.join(t for _,t in hierarchy),'url':f'https://docs.blip.ai/#{anchor}','file':rel.as_posix(),'chars':len(text)})
    write_json(KNOW/'docs'/'index.json',rows)
    write_json(KNOW/'docs'/'manifest.json',{'url':'https://docs.blip.ai/','retrieved_at':datetime.fromtimestamp(raw.stat().st_mtime,timezone.utc).isoformat(),'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'sections':len(rows),'note':'Snapshot requested by user. Not a claim that all pages or operations have been validated.'})
    return rows

def search_index(docs, post):
    db=sqlite3.connect(KNOW/'search.sqlite3')
    db.execute('DROP TABLE IF EXISTS search')
    db.execute('CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, source UNINDEXED, title, path UNINDEXED, body, tokenize="unicode61 remove_diacritics 2")')
    for row in docs:
        db.execute('INSERT INTO search VALUES(?,?,?,?,?)',(row['id'],'official',row['path'],row.get('file') or row['url'],(ROOT / row['file']).read_text(encoding='utf-8') if row.get('file') else row['path']))
    for row in post:
        path=f'knowledge/postman/requests/{row["id"]}.json'
        db.execute('INSERT INTO search VALUES(?,?,?,?,?)',(row['id'],'postman',row['name'],path,json.dumps(row,ensure_ascii=False)))
    local_files=sorted((KNOW/'guides').glob('*.md'))+sorted((KNOW/'observations').glob('*.md'))+sorted((KNOW/'observations').glob('*.json'))
    for i,path in enumerate(local_files,1):
        body=path.read_text(encoding='utf-8')
        title=body.splitlines()[0].lstrip('# ') if path.suffix=='.md' else path.stem
        db.execute('INSERT INTO search VALUES(?,?,?,?,?)',(f'local-{i:03}','local',title,path.relative_to(ROOT).as_posix(),body))
    db.commit();db.close()

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true');args=parser.parse_args()
    collection = ROOT / 'Docs' / 'Blip.postman_collection.json'
    post = postman() if collection.is_file() else []
    docs = documentation(args.refresh)
    search_index(docs, post)
    print(json.dumps({'documentation_sections':len(docs),'postman_requests':len(post),'search_index':'knowledge/search.sqlite3'}))
if __name__=='__main__':main()
