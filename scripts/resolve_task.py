"""Find a small set of Blip procedures locally; never executes the selected operation."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALIASES = {
    'publique': 'publicar', 'publica': 'publicar', 'publicacao': 'publicar',
    'fluxos': 'fluxo', 'flows': 'fluxo', 'flow': 'fluxo', 'bots': 'bot',
    'relatorios': 'relatorio', 'personalizados': 'personalizado',
    'personalizadas': 'personalizado', 'mensagens': 'mensagem',
    'ativas': 'ativa', 'ativos': 'ativa', 'servicos': 'servico',
    'roteadores': 'roteador', 'routers': 'router', 'subbots': 'subbot',
    'crie': 'criar', 'construa': 'construir', 'altere': 'alterar',
    'analise': 'analisar', 'olhe': 'inspecionar', 'compare': 'comparar',
    'comparacao': 'comparar', 'extracoes': 'extracao', 'extraia': 'extrair',
    'permissoes': 'permissao', 'contatos': 'contato', 'atendentes': 'atendente',
    'modelos': 'modelo', 'intencoes': 'intencao', 'entidades': 'entidade',
    'scripts': 'script', 'templates': 'template', 'plugins': 'plugin',
    'metricas': 'metrica', 'filas': 'fila', 'tickets': 'ticket',
    'formularios': 'formulario', 'websockets': 'websocket', 'buckets': 'bucket',
    'subfluxos': 'subfluxo', 'subflows': 'subflow', 'importacoes': 'importacao',
}


def normalize(text):
    text = ''.join(c for c in unicodedata.normalize('NFKD', text.lower()) if not unicodedata.combining(c))
    return ' '.join(ALIASES.get(t, t) for t in re.findall(r'[a-z0-9]+', text))


def load_catalog():
    return json.loads((ROOT / 'knowledge/operations.json').read_text(encoding='utf-8'))['operations']


def resolve(query, operations=None, limit=3):
    operations = load_catalog() if operations is None else operations
    normalized = ' ' + normalize(query) + ' '
    ranked = []
    for op in operations:
        hits = [term for term in op['keywords'] if ' ' + normalize(term) + ' ' in normalized]
        score = sum(op['keywords'][term] for term in hits)
        if score:
            ranked.append((score, op['id'], op, hits))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    return [{**{k: v for k, v in op.items() if k != 'keywords'},
             'skill_path': f".agents/skills/{op['skill']}/SKILL.md", 'score': score, 'matched': hits}
            for score, _, op, hits in ranked[:max(1, min(limit, 10))]]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('query', nargs='?')
    p.add_argument('--limit', type=int, default=3)
    p.add_argument('--list', action='store_true')
    p.add_argument('--operation')
    a = p.parse_args()
    catalog = load_catalog()
    if a.list:
        result = [{k: op[k] for k in ('id', 'title', 'skill', 'readiness')} for op in catalog]
    elif a.operation:
        found = [op for op in catalog if op['id'] == a.operation]
        if not found:
            p.error('Operação desconhecida; use --list.')
        result = [{k: v for k, v in found[0].items() if k != 'keywords'}]
    elif a.query:
        result = resolve(a.query, catalog, a.limit)
    else:
        p.error('Informe o pedido, --operation ou --list.')
    print(json.dumps({'mode': 'local-discovery-only', 'matches': result,
        'next': 'Leia a skill da operação e knowledge/guides/operation-workflow.md. Não execute todos os candidatos.',
        'fallback': None if result else 'Use blip-knowledge: busque o nome do recurso na documentação e investigue a capacidade no escopo autorizado.'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
