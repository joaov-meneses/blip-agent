"""Check local structural invariants of the observed Builder export format; not a full schema."""
import argparse,json,sys
from pathlib import Path

def check_import_subflows(document):
    """Check the packaged subflows of the observed native Portal import format.

    This is local package validation, not a remote existence/publication check.
    Empty configuration objects are valid; absent configuration is not.
    """
    errors = []
    references = {
        node['shortNameOfSubflow']
        for node in document['flow'].values()
        if isinstance(node, dict) and isinstance(node.get('shortNameOfSubflow'), str)
        and node['shortNameOfSubflow']
    }
    package = document.get('subflows')
    if package is None and not references:
        return errors
    if not isinstance(package, list):
        return ['Importação bloqueada: subflows precisa ser uma lista com as implementações referenciadas.']
    names = set()
    for index, item in enumerate(package):
        location = f'subflows[{index}]'
        if not isinstance(item, dict) or not isinstance(item.get('shortName'), str) or not item['shortName']:
            errors.append(f'Importação bloqueada: {location} sem shortName válido.')
            continue
        name = item['shortName']
        if name in names:
            errors.append(f'Importação bloqueada: shortName duplicado no pacote: {name}.')
        names.add(name)
        inner = item.get('flow')
        if not isinstance(inner, dict) or not inner:
            errors.append(f'Importação bloqueada: {name} sem implementação flow não vazia.')
        else:
            for required in ('onboarding', 'fallback', 'end'):
                node = inner.get(required)
                if not isinstance(node, dict) or node.get('id') != required:
                    errors.append(f'Importação bloqueada: {name} sem controle nativo válido: {required}.')
            for state_id, node in inner.items():
                if not isinstance(node, dict) or node.get('id') != state_id:
                    errors.append(f'Importação bloqueada: {name}/{state_id} não é um estado válido com id correspondente.')
                elif node.get('shortNameOfSubflow'):
                    errors.append(f'Importação bloqueada: {name} contém subfluxo aninhado; formato não validado por este verificador.')
        if not isinstance(item.get('configuration'), dict):
            errors.append(f'Importação bloqueada: {name} sem objeto configuration; não completar com vazio por inferência.')
    missing = references - names
    if missing:
        errors.append('Importação bloqueada: referências sem implementação no pacote: ' + ', '.join(sorted(missing)) + '.')
    return errors


def check(document, for_import=False):
    errors=[];warnings=[]
    if not isinstance(document,dict) or not isinstance(document.get('flow'),dict):
        return {'errors':['Esperado export do Portal com objeto flow. Formato desconhecido; não converter implicitamente.'],'warnings':[]}
    flow=document['flow'];roots=[];references=[]
    if for_import:
        errors.extend(check_import_subflows(document))
    subflow_names = {
        node.get('shortNameOfSubflow') for node in flow.values()
        if isinstance(node, dict) and node.get('shortNameOfSubflow')
    }
    if subflow_names:
        package = document.get('subflows')
        packaged_names = {
            item.get('shortName') for item in package
            if isinstance(item, dict) and isinstance(item.get('flow'), dict) and item['flow']
        } if isinstance(package, list) else set()
        missing = sorted(subflow_names - packaged_names)
        if missing:
            warnings.append(
                'Importação Builder: conteúdo interno de subfluxos ausente no pacote subflows: '
                + ', '.join(missing)
                + '. O arquivo não é autossuficiente para reimportação; o Portal pode desativar referências antigas.'
            )
    # Portal importFlow requires these control blocks before showing confirmation.
    for required in ('onboarding','fallback'):
        if not isinstance(flow.get(required),dict):
            errors.append(f'Importação Builder: bloco obrigatório ausente ou inválido: {required}')
    for key,node in flow.items():
        if not isinstance(node,dict):errors.append(f'{key}: bloco não é objeto');continue
        if node.get('id')!=key:errors.append(f'{key}: id não coincide com a chave')
        if node.get('root') is True:roots.append(key)
        default_output = node.get('$defaultOutput')
        if not isinstance(default_output,dict) or not default_output.get('stateId'):
            errors.append(f'{key}: saída padrão sem stateId; o validador de publicação do Portal rejeita mesmo com flags $invalid falsas')
        for i,output in enumerate(node.get('$conditionOutputs',[])):
            if not isinstance(output,dict) or not output.get('stateId'):errors.append(f'{key}: saída condicional {i} sem stateId')
        for wrap in node.get('$contentActions',[]):
            action=wrap.get('action',{})
            mirror=action.get('$cardContent',{}).get('document')
            if action.get('type')=='SendMessage' and mirror is not None and mirror!=action.get('settings'):
                warnings.append(f'{key}: $cardContent.document difere de settings; revisar visualização versus mensagem')
        for slot in ('$enteringCustomActions','$leavingCustomActions'):
            for action in node.get(slot,[]):
                if action.get('type') in ('ExecuteScript','ExecuteScriptV2'):
                    settings=action.get('settings',{})
                    for field in ('source','function','outputVariable'):
                        if not settings.get(field):errors.append(f'{key}: {action["type"]} sem {field}')
        for output in [node.get('$defaultOutput'),*node.get('$conditionOutputs',[])]:
            if isinstance(output,dict) and output.get('stateId'):
                target=output['stateId']
                if '{{' in str(target):warnings.append(f'{key}: destino dinâmico requer teste de runtime')
                elif target not in flow:errors.append(f'{key}: destino inexistente {target}')
                else:references.append((key,target))
    if len(roots)!=1:errors.append(f'Esperado exatamente um bloco root; encontrados {len(roots)}')
    # Include conditional edges: conditions can close an automatic loop too.
    # This is a conservative graph check; dynamic targets/condition feasibility
    # still require runtime verification.
    automatic={}
    for key,node in flow.items():
        if not isinstance(node,dict):continue
        waits=any(w.get('input',{}).get('bypass') is False for w in node.get('$contentActions',[]))
        if not waits and not node.get('shortNameOfSubflow'):
            outputs=[node.get('$defaultOutput'),*node.get('$conditionOutputs',[])]
            automatic[key]=list(dict.fromkeys(
                output['stateId'] for output in outputs
                if isinstance(output,dict) and output.get('stateId') in flow
                and output.get('typeOfStateId','state')=='state'
            ))
    reported=set()
    visited=set();active=set();trail=[]
    def visit(current):
        if current in active:
            cycle=trail[trail.index(current):]
            identity=tuple(sorted(cycle))
            if identity not in reported:
                errors.append('Ciclo automático sem espera (saídas padrão/condicionais): '+' -> '.join(cycle+[current]))
                reported.add(identity)
            return
        if current in visited or current not in automatic:return
        active.add(current);trail.append(current)
        for target in automatic[current]:visit(target)
        trail.pop();active.remove(current);visited.add(current)
    for start in automatic:
        visit(start)
    def flags(value,path):
        if isinstance(value,dict):
            for k,v in value.items():
                if k.startswith('$invalid') and v is True:errors.append(path+'/'+k+': sinalizado inválido no export')
                flags(v,path+'/'+k)
        elif isinstance(value,list):
            for i,v in enumerate(value):flags(v,path+'/'+str(i))
    flags(document,'')
    warnings.append('Checagem estrutural parcial: não valida schema completo, semântica, scripts, APIs, autorização nem runtime.')
    return {'blocks':len(flow),'roots':roots,'references':len(references),'errors':errors,'warnings':warnings}

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('file',type=Path)
    p.add_argument('--for-import', action='store_true', help='Bloqueia pacote nativo incompleto/ambíguo de subfluxos; não comprova existência remota ou publicação.')
    a=p.parse_args()
    result=check(json.loads(a.file.read_text(encoding='utf-8-sig')), for_import=a.for_import);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(result['errors']))
if __name__=='__main__':main()
