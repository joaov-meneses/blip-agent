"""Normalize HAR WebSocket frames or JSONL into a sanitized, non-replayable catalog."""
from __future__ import annotations
import argparse,hashlib,json,sys
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
from build_knowledge import template,shape
from summarize_capture import uri_template

def frames_from(path):
    if path.suffix.lower() in {'.jsonl','.ndjson'}:
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if line.strip():yield json.loads(line)
        return
    obj=json.loads(path.read_text(encoding='utf-8-sig'))
    entries=obj.get('log',{}).get('entries',[]) if isinstance(obj,dict) else []
    for i,entry in enumerate(entries):
        url=entry.get('request',{}).get('url','').split('?')[0]
        for f in entry.get('_webSocketMessages',[]):
            yield {'connection':f'har-{i}','url':url,'timestamp':f.get('time'),'direction':f.get('type'),'opcode':f.get('opcode',1),'data':f.get('data')}

def normalize(frames):
    result=[]
    for i,f in enumerate(frames,1):
        direction={'send':'out','sent':'out','receive':'in','received':'in','recv':'in','out':'out','in':'in'}.get(f.get('direction'),'unknown')
        data=f.get('data');payload=None
        if f.get('opcode') not in (None,1):payload=None
        elif isinstance(data,dict):payload=data
        elif isinstance(data,str):
            try:payload=json.loads(data)
            except json.JSONDecodeError:pass
        row={'sequence':i,'connection':str(f.get('connection','unknown')),'timestamp':f.get('timestamp'),'direction':direction,'opcode':f.get('opcode'),'socket':template(str(f.get('url','')).split('?')[0]),'action':f.get('action'),'kind':'non-json-or-binary'}
        if isinstance(payload,dict):
            if 'state' in payload and 'method' not in payload:row['kind']='session'
            elif 'method' in payload:row['kind']='command'
            elif 'event' in payload:row['kind']='notification'
            elif 'content' in payload:row['kind']='message'
            else:row['kind']='other-json'
            # Exclude authentication/session content, message text, headers and metadata.
            for k in ['id','method','uri','type','status','event']:
                if k in payload:row[k]=template(uri_template(payload[k])) if k=='uri' else template(payload[k])
            if 'to' in payload:
                dest=str(payload['to'])
                row['destination']=dest if dest.startswith('postmaster@') or dest=='builder.hosting@msging.net' else '<identity>'
            if row['kind']=='command':
                if 'resource' in payload:row['resource_shape']=shape(payload['resource'])
                if isinstance(payload.get('reason'),dict):row['reason_code']=payload['reason'].get('code')
        result.append(row)
    # Request IDs must remain correlatable within a connection without persisting raw IDs.
    # template() masks UUIDs: use original IDs only in transient grouping.
    return result

def catalog(frames):
    frames=list(frames);rows=normalize(frames);pending=defaultdict(list);pairs=[]
    for f,row in zip(frames,rows):
        payload=f.get('data')
        if isinstance(payload,str):
            try:payload=json.loads(payload)
            except json.JSONDecodeError:continue
        if not isinstance(payload,dict) or 'id' not in payload or row['kind']!='command':continue
        key=(row['connection'],str(payload['id']))
        # Preserve equality without keeping source IDs; useful even for non-UUID IDs.
        row['id']='id-'+hashlib.sha256((key[0]+'\0'+key[1]).encode()).hexdigest()[:16]
        if row['direction']=='out' and 'status' not in payload:pending[key].append(row)
        elif row['direction']=='in' and 'status' in payload:
            queue=pending.get(key,[])
            if queue:
                req=queue.pop(0);pairs.append({'connection':key[0],'request_sequence':req['sequence'],'response_sequence':row['sequence'],'method':req.get('method'),'uri':req.get('uri'),'status':row.get('status')})
            else:row['unmatched_response']=True
    unmatched=[r['sequence'] for q in pending.values() for r in q]
    return {'frames':rows,'pairs':pairs,'unmatched_requests':unmatched,'note':'Sanitized shapes, not executable payloads. Empty frames means no WebSocket messages present; HAR handshakes alone are insufficient.'}

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=catalog(frames_from(a.input));result['imported_at']=datetime.now(timezone.utc).isoformat();result['source_sha256']=hashlib.sha256(a.input.read_bytes()).hexdigest()
    if a.out.exists():p.error('Saída já existe; use um nome novo.')
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'frames':len(result['frames']),'pairs':len(result['pairs']),'unmatched':len(result['unmatched_requests']),'output':str(a.out),'live_capture':False}))
if __name__=='__main__':main()
