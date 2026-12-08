"""Generate a deterministic, connected Builder editor export from observed schemas.

No network operations. This generates an editor document, never a compiled runtime.
"""
import copy,json,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def uid(label):return str(uuid.uuid5(uuid.NAMESPACE_URL,'blip-agent-lab/'+label))
def action(kind,settings,label):
    return {'$id':uid(label),'$typeOfContent':'','$title':label,'$invalid':False,'type':kind,'settings':settings,'conditions':[]}
def content(mime,value,label,kind='text'):
    settings={'id':uid(label+'/message'),'type':mime,'content':value}
    a=action('SendMessage',settings,label);a['$typeOfContent']=kind
    a['$cardContent']={'document':copy.deepcopy(settings),'editable':True,'deletable':True,'position':'left'}
    return {'action':a,'$invalid':False}
def user_input(wait,label):
    return {'input':{'bypass':not wait,'$cardContent':{'document':{'id':uid(label+'/input'),'type':'text/plain','textContent':'Entrada do usuário','content':'Entrada do usuário'},'editable':False,'deletable':True,'position':'right','editing':False},'$invalid':False},'$invalid':False}
def output(source,target,values):
    return {'stateId':target,'typeOfStateId':'state','$id':uid(source+'/'+target),'$connId':uid(source+'/'+target+'/connection'),'conditions':[{'source':'input','comparison':'equals','values':values}],'$invalid':False}
def block(id,title,x,y,default,wait=True,messages=()):
    return {'id':id,'root':id=='onboarding','$title':title,'$position':{'left':str(x)+'px','top':str(y)+'px'},
        '$contentActions':[content('text/plain',v,id+'/'+str(i)) for i,v in enumerate(messages)]+[user_input(wait,id)],
        '$conditionOutputs':[],'$defaultOutput':{'stateId':default,'$invalid':False},
        '$enteringCustomActions':[],'$leavingCustomActions':[],'$localCustomActions':[],'$inputSuggestions':[],
        '$tags':[],'isAiGenerated':False,'$invalidContentActions':False,'$invalidOutputs':False,'$invalidCustomActions':False,'$invalid':False}
def generate():
    specs=[('onboarding','Início',480,80,'welcome',True,()),
        ('fallback','Exceções',900,80,'error',False,()),
        ('welcome','01 - Menu do laboratório',480,250,'error',True,()),
        ('script2','02 - Script 2.0 e contexto',160,460,'welcome',True,('Script 2.0: {{labScriptResult}}','Envie menu para voltar.')),
        ('structure','03 - Estrutura e conexões',480,460,'welcome',True,('Você está no bloco structure. As conexões usam stateId; as posições usam $position.','Envie menu para voltar.')),
        ('finish','04 - Encerramento',800,460,'welcome',True,('Teste encerrado. Envie qualquer mensagem para abrir o menu novamente.',)),
        ('error','05 - Entrada inesperada',1100,250,'welcome',False,('Opção não reconhecida. Escolha uma opção do menu.',))]
    flow={s[0]:block(*s) for s in specs}
    menu={'text':'Laboratório Blip Agent — escolha um teste:','scope':'immediate','options':[{'text':t} for t in ['Script 2.0','Estrutura','Encerrar']]}
    flow['welcome']['$contentActions'].insert(0,content('application/vnd.lime.select+json',menu,'welcome/menu','select-immediate'))
    flow['fallback']['$contentActions'] = []
    for state in flow.values():
        actions = []
        for index, item in enumerate(state['$contentActions']):
            if 'action' in item:
                actions.append(content(
                    'application/vnd.lime.chatstate+json',
                    {'state': 'composing', 'interval': 1000},
                    f"{state['id']}/typing/{index}",
                    'typing',
                ))
            actions.append(item)
        state['$contentActions'] = actions
    flow['welcome']['$inputSuggestions']=[o['text'] for o in menu['options']]
    flow['welcome']['$conditionOutputs']=[output('welcome',target,values) for target,values in [('script2',['Script 2.0','1']),('structure',['Estrutura','2']),('finish',['Encerrar','3'])]]
    for source,target in [('onboarding','welcome'),('fallback','error'),('error','welcome')]:
        edge=output(source,target,['.*']);edge['conditions'][0]['comparison']='matches';flow[source]['$conditionOutputs']=[edge]
    source=(ROOT/'examples/scripts/script2-context.js').read_text(encoding='utf-8')
    flow['script2']['$enteringCustomActions']=[action('ExecuteScriptV2',{'function':'run','source':source,'inputVariables':[],'outputVariable':'labScriptResult'},'Validar contexto assíncrono')]
    return {'flow':flow,'configuration':{'builder:minimumIntentScore':'0.5','builder:stateTrack':'false','builder:#localTimeZone':'E. South America Standard Time'},'globalActions':{'id':'global-actions','$contentActions':[],'$localCustomActions':[],'isAiGenerated':False,'$tags':[],'$enteringCustomActions':[],'$leavingCustomActions':[],'$inputSuggestions':[],'$defaultOutput':{'stateId':'fallback'},'$conditionOutputs':[]}}
if __name__ == '__main__':
    path = ROOT / 'examples/flows/demo-builder.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(generate(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(path)
