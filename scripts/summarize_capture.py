"""Summarize recorded frames without dumping session credentials or resource values."""
import argparse, collections, json, re, sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

def payload(frame):
    value=frame.get('data')
    if isinstance(value,str):
        try: return json.loads(value)
        except ValueError: return None
    return value if isinstance(value,dict) else None

def uri_template(uri):
    value=unquote(unquote(str(uri)))
    value=re.sub(r'/users/[^/?]+','/users/{user}',value)
    value=re.sub(r'[\w.+%-]+@[\w.-]+@blip\.ai','{user}',value)
    value=re.sub(r'(?<![\w])[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}','{uuid}',value)
    value=re.sub(r'([?&](?:access_token|token|key|secret|authorization|code)=)[^&]*',r'\1{redacted}',value,flags=re.I)
    return value

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--action');p.add_argument('--backup',type=Path);p.add_argument('--out',type=Path)
    a=p.parse_args();rows=[json.loads(x) for x in a.file.read_text(encoding='utf-8').splitlines() if x.strip()]
    pending={};operations=collections.Counter();sessions=[];sequence=[];backups={}
    for f in rows:
        d=payload(f)
        if not isinstance(d,dict):continue
        if d.get('state'):
            identity=str(d.get('from',''))
            principal='portal-user' if '@blip.ai' in identity else 'not-determined'
            sessions.append({'connection':f['connection'],'direction':f['direction'],'state':d['state'],'scheme':d.get('authentication',{}).get('scheme') if isinstance(d.get('authentication'),dict) else None,'principal':principal})
        if 'method' not in d:continue
        key=(f['connection'],d.get('id'))
        if f.get('direction')=='out' and 'status' not in d:
            pending[key]=(f,d)
        elif f.get('direction')=='in' and 'status' in d and key in pending:
            request,cmd=pending.pop(key)
            uri=uri_template(cmd.get('uri',''))
            if not a.action or request.get('action')==a.action:
                operations[(request.get('action'),cmd.get('method'),cmd.get('to'),uri,d.get('status'))]+=1
                sequence.append({'at':request['timestamp'],'connection':request['connection'],'method':cmd['method'],'to':cmd.get('to'),'uri':uri,'type':cmd.get('type'),'resource_keys':list(cmd['resource']) if isinstance(cmd.get('resource'),dict) else type(cmd.get('resource')).__name__,'status':d.get('status')})
            if cmd.get('method')=='get' and uri.startswith('/buckets/blip_portal:builder_working_') and d.get('status')=='success':
                backups[uri.split('?')[0].split(':')[-1]]=d
    if a.backup:
        from capture_blip import private_path
        directory=private_path(a.backup);directory.mkdir(parents=True,exist_ok=False)
        for name,doc in backups.items():(directory/(name+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
    result={'frames':len(rows),'operations':[{'action':k[0],'method':k[1],'to':k[2],'uri':k[3],'status':k[4],'count':n} for k,n in operations.items()],
            'sequence':sorted(sequence,key=lambda x:x['at']) if a.action else [],'sessions':sessions if not a.action else [],'backed_up':list(backups) if a.backup else []}
    text=json.dumps(result,ensure_ascii=False,indent=2)
    if a.out:a.out.write_text(text,encoding='utf-8');print(json.dumps({'saved':str(a.out),'operations':len(result['operations'])}))
    else:print(text)

if __name__=='__main__':main()
