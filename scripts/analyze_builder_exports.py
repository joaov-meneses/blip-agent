"""Create a value-free structural inventory from private Builder exports."""
import argparse,json,collections
from pathlib import Path

ACTION_SLOTS=['$enteringCustomActions','$leavingCustomActions','$afterStateChangedActions','$localCustomActions']
def analyze(paths):
    counts=collections.Counter();keys=collections.defaultdict(set);nodekeys=collections.Counter();mimes=collections.Counter();sources=collections.Counter();comparisons=collections.Counter();subflows=set();blocks=0
    def action(a):
        name=a.get('type','unknown');counts[name]+=1;keys[name].update(a.get('settings',{}))
        if name in ('SendMessage','SendRawMessage','SendMessageFromHttp'):mimes[a.get('settings',{}).get('type','unknown')]+=1
        for c in a.get('conditions',[]):condition(c)
    def condition(c):
        sources[c.get('source','input')]+=1;comparisons[c.get('comparison','equals')]+=1
    for path in paths:
        d=json.loads(path.read_text(encoding='utf-8-sig'))
        for n in d['flow'].values():
            blocks+=1;nodekeys.update(n.keys())
            if n.get('shortNameOfSubflow'):subflows.add(n['shortNameOfSubflow'])
            for slot in ACTION_SLOTS:
                for a in n.get(slot,[]):action(a)
            for wrap in n.get('$contentActions',[]):
                if 'action' in wrap:action(wrap['action'])
            for output in n.get('$conditionOutputs',[]):
                for c in output.get('conditions',[]):condition(c)
    return {'evidence':'validated-api','counting':'Action slots and content.action only; excludes mirrored $cardContent and global actions',
        'exports':len(paths),'blocks':blocks,'node_fields':dict(sorted(nodekeys.items())),
        'actions':{k:{'count':counts[k],'settings_fields':sorted(keys[k])} for k in sorted(counts)},
        'message_mime_types':dict(mimes),'condition_sources':dict(sources),'condition_comparisons':dict(comparisons),
        'referenced_subflows_count':len(subflows),'subflow_contents_included':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=analyze(sorted(a.directory.glob('*/published-export.json')))
    if not result['exports']:raise SystemExit('No exports')
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'exports':result['exports'],'blocks':result['blocks'],'actions':list(result['actions'])}))
