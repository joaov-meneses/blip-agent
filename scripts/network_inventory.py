"""Build a small operation index from private captures, without payload values."""
import argparse, collections, hashlib, json, sys
from pathlib import Path
from import_ws import catalog, frames_from

def inventory(paths):
    sources=[];operations=collections.defaultdict(lambda:{'requests':0,'success':0,'failure':0,'unmatched':0,'actions':set()})
    total_frames=total_pairs=0
    for path in paths:
        data=catalog(frames_from(path));total_frames+=len(data['frames']);total_pairs+=len(data['pairs'])
        statuses={p['request_sequence']:p['status'] for p in data['pairs']}
        sources.append({'path':str(path).replace('\\','/'),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                        'frames':len(data['frames']),'pairs':len(data['pairs']),
                        'unmatched_requests':len(data['unmatched_requests']),
                        'sockets':sorted({f['socket'] for f in data['frames']})})
        for f in data['frames']:
            if f.get('kind')!='command' or f['direction']!='out' or 'status' in f:continue
            key=(f['socket'],f.get('destination'),f.get('method'),f.get('uri'))
            row=operations[key];row['requests']+=1;row['actions'].add(f.get('action'))
            status=statuses.get(f['sequence'],'unmatched');row[status if status in ('success','failure') else 'unmatched']+=1
    return {'evidence':'observed-network','note':'Labels associate time windows, not proven causality. No replay payloads. Read source coverage limits.',
            'frames':total_frames,'pairs':total_pairs,'sources':sources,
            'operations':[{'socket':k[0],'to':k[1],'method':k[2],'uri':k[3],**{x:y for x,y in v.items() if x!='actions'},'actions':sorted(x for x in v['actions'] if x)} for k,v in sorted(operations.items(),key=lambda kv:str(kv[0]))]}

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('inputs',type=Path,nargs='+');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=inventory(a.inputs);a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'frames':result['frames'],'pairs':result['pairs'],'operations':len(result['operations']),'out':str(a.out)}))

if __name__=='__main__':main()
