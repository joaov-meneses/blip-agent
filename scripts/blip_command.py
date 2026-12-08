"""Review and run a bounded Blip command. Dry-run is default; never retries writes."""
from __future__ import annotations
import argparse, json, os, re, sys, uuid
from pathlib import Path
from urllib.parse import urlparse, unquote
import requests
from build_knowledge import template, shape

ROOT=Path(__file__).resolve().parents[1]
LOCAL_PROFILES = ROOT / 'config' / 'environments.json'
EXAMPLE_PROFILES = ROOT / 'config' / 'environments.example.json'

def load_profiles():
    source = LOCAL_PROFILES if LOCAL_PROFILES.is_file() else EXAMPLE_PROFILES
    return json.loads(source.read_text(encoding='utf-8'))['profiles']


READ_ROOTS={'buckets','resources','contexts','contacts','subflows'}
DESTINATIONS={'postmaster@msging.net','postmaster@builder.msging.net','postmaster@desk.msging.net','postmaster@analytics.msging.net','postmaster@ai.msging.net','postmaster@wa.gw.msging.net'}

def validate(command,profile,allow_write=False):
    if not isinstance(command,dict): raise ValueError('Command precisa ser objeto JSON.')
    if set(command)-{'id','to','method','uri','type','resource'}: raise ValueError('Campos de envelope não suportados; revisar manualmente.')
    method=command.get('method');uri=command.get('uri','')
    if method not in {'get','set','merge','delete'}: raise ValueError('Método LIME não suportado.')
    if not isinstance(uri,str) or not uri.startswith('/') or uri.startswith('//'): raise ValueError('Somente URIs relativas; alvos lime:// exigem revisão específica.')
    decoded=unquote(uri).lower()
    if '{{' in json.dumps(command) or '<string>' in json.dumps(command): raise ValueError('Resolva os placeholders antes de preparar a execução.')
    if any(x in decoded for x in ['..','\\','\r','\n']): raise ValueError('URI inválida.')
    dest=command.get('to','postmaster@msging.net')
    if dest not in DESTINATIONS: raise ValueError('Destinatário fora do conjunto documentado deste runner; usar workflow específico.')
    root=decoded.lstrip('/').split('/')[0].split('?')[0]
    dangerous=bool(re.search(r'/(publish|install|dispatch|send|campaign|close|transfer|reset)(?:[/?-]|$)',decoded))
    is_read=method=='get' and root in READ_ROOTS and not dangerous
    if not is_read:
        if profile['mode']=='read-only': raise ValueError('Perfil somente leitura; operação bloqueada.')
        if not allow_write: raise ValueError('Operação mutável/não classificada. Revisar e usar --allow-write apenas com autorização existente.')
        # Deliberately bounded writes: no inferred publication endpoints or messages.
        if profile['mode'] != 'lab-write': raise ValueError('Escritas deste runner restritas ao laboratório identificado.')
        path=decoded.split('?')[0]
        if method not in {'set','merge','delete'} or dest!='postmaster@msging.net' or not (path.startswith('/buckets/blip-agent-lab:') or path=='/buckets/blip_portal:builder_working_flow'):
            raise ValueError('Runner grava somente buckets de laboratório e rascunho Builder; demais operações exigem procedimento específico.')
        if method!='delete' and ('resource' not in command or not command.get('type')): raise ValueError('Escrita precisa de type e resource.')
    endpoint=urlparse(profile['commands_url'])
    if endpoint.scheme!='https' or endpoint.netloc!=profile['tenant']+'.http.msging.net' or endpoint.path!='/commands' or endpoint.query or endpoint.fragment:
        raise ValueError('Endpoint não corresponde ao contrato esperado.')
    return is_read

def send(session,url,key,command):
    response=session.post(url,json=command,headers={'Authorization':key if key.startswith('Key ') else 'Key '+key,'Content-Type':'application/json'},timeout=(10,65),allow_redirects=False)
    if response.status_code!=200: raise ValueError(f'HTTP {response.status_code}; não foi feito retry.')
    try: body=response.json()
    except ValueError as exc: raise ValueError('Resposta HTTP não é JSON.') from exc
    if not isinstance(body,dict) or body.get('id')!=command['id']: raise ValueError('Resposta sem correlação de ID; reconciliar manualmente.')
    if body.get('status')!='success':
        reason=body.get('reason',{})
        raise ValueError(f'Command failure; code={reason.get("code") if isinstance(reason,dict) else "unknown"}. Conteúdo omitido; não foi feito retry.')
    return body

def assert_identity(response,profile):
    actual=response.get('to','').split('/')[0]
    if actual!=profile['bot_id']+'@msging.net': raise ValueError('Identidade da resposta difere do bot esperado; execução interrompida.')

def local_path(path):
    resolved=Path(path).resolve()
    if not resolved.is_relative_to((ROOT/'.local').resolve()): raise ValueError('Respostas e backups devem ficar em .local/.')
    if resolved.exists(): raise ValueError('Arquivo já existe; use um novo nome para preservar o backup.')
    return resolved

def main():
    sys.stdout.reconfigure(encoding='utf-8');sys.stderr.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',type=Path);p.add_argument('--profile',required=True);p.add_argument('--execute',action='store_true');p.add_argument('--allow-write',action='store_true');p.add_argument('--out',type=Path)
    a=p.parse_args();profiles=load_profiles()
    if a.profile not in profiles:p.error('Perfil desconhecido')
    profile=profiles[a.profile];command=json.loads(a.command.read_text(encoding='utf-8-sig'));command['id']=str(uuid.uuid4())
    is_read=validate(command,profile,a.allow_write)
    out=local_path(a.out) if a.out else None
    print(json.dumps({'mode':'execute' if a.execute else 'dry-run','profile':a.profile,'bot':profile['bot_id'],'read':is_read,'command':{k:shape(v) if k=='resource' else template(v) for k,v in command.items()}},ensure_ascii=False))
    if not a.execute:return
    if not LOCAL_PROFILES.is_file():
        raise ValueError('Configure config/environments.json antes de executar comandos remotos.')
    key=os.environ.get(profile['key_env'],'').strip()
    if not key:raise ValueError('Credencial ausente: configure '+profile['key_env']+' fora do histórico de comandos e dos prompts.')
    with requests.Session() as session:
        probe={'id':str(uuid.uuid4()),'to':'postmaster@msging.net','method':'get','uri':'/buckets'}
        identity=send(session,profile['commands_url'],key,probe);assert_identity(identity,profile)
        if not is_read:
            prior={'id':str(uuid.uuid4()),'to':'postmaster@msging.net','method':'get','uri':command['uri']}
            # Missing prior resource intentionally stops writes; new keys need a tailored workflow.
            before=send(session,profile['commands_url'],key,prior);assert_identity(before,profile)
            backup=ROOT/'.local/backups'/f'{profile["bot_id"]}-{command["id"]}.json'
            backup.parent.mkdir(parents=True,exist_ok=True);backup.write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({'backup':str(backup.relative_to(ROOT))}))
        response=send(session,profile['commands_url'],key,command);assert_identity(response,profile)
    if out:
        out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(response,ensure_ascii=False,indent=2),encoding='utf-8')
    resource=response.get('resource')
    print(json.dumps({'id':response['id'],'status':response['status'],'type':response.get('type'),'resource_kind':type(resource).__name__,'item_count':len(resource.get('items',[])) if isinstance(resource,dict) and 'items' in resource else None,'saved':str(out) if out else None,'effect_verified':False}))

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,requests.RequestException) as exc:
        print('Erro: '+str(exc),file=sys.stderr);sys.exit(1)
