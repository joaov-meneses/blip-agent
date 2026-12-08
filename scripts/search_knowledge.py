"""Return small ranked references; read only the chosen files afterward."""
import argparse,json,re,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ALIASES={'publicar':'publish flow builder','publicacao':'publish flow builder','publicação':'publish flow builder','roteador':'router tunnel','servicos':'services applications','serviços':'services applications','variavel':'context variable','variável':'context variable','atendente':'desk attendant','contatos':'contacts','mensagem':'message','recursos':'resources','permissoes':'permissions','permissões':'permissions'}
def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('query');p.add_argument('--limit',type=int,default=8);p.add_argument('--source',choices=['official','postman','local']);args=p.parse_args()
    terms=re.findall(r'[\w-]+',args.query.lower())
    words=[]
    for term in terms: words.extend(ALIASES.get(term,term).split())
    query=' OR '.join('"'+x.replace('"','')+'"' for x in dict.fromkeys(words))
    if not query: p.error('Consulta vazia')
    index = ROOT / 'knowledge/search.sqlite3'
    if not index.is_file():
        p.error('Execute python scripts/reindex_knowledge.py para criar o índice local.')
    db = sqlite3.connect(index)
    db.row_factory = sqlite3.Row
    sql='SELECT id,source,title,path, snippet(search,4,"[", "]", " … ", 24) AS excerpt FROM search WHERE search MATCH ?'
    params=[query]
    if args.source:sql+=' AND source=?';params.append(args.source)
    sql+=' ORDER BY bm25(search,0,0,6,0,1) LIMIT ?';params.append(max(1,min(args.limit,30)))
    print(json.dumps([dict(r) for r in db.execute(sql,params)],ensure_ascii=False,indent=2))
if __name__=='__main__':main()
