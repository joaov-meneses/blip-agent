"""Select observed Analytics recipes without network access or private captures."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def select(data, tab, contains=None, schemas=False):
    selected = []
    for op in data['tabs'][tab]['operations']:
        if contains and contains.casefold() not in (str(op.get('uri', '')) + ' ' + str(op.get('to', ''))).casefold():
            continue
        keys = ['method', 'to', 'uri', 'request_type', 'response_type', 'statuses']
        if schemas:
            keys += ['request_shape', 'response_shape']
        row = {k: op.get(k) for k in keys}
        row['effect'] = 'read-candidate-review-uri' if op.get('method') == 'get' else 'mutation-observed'
        selected.append(row)
    result = {'mode': 'local-catalog-only', 'evidence': 'observed-network', 'date_utc': data.get('date_utc'),
              'tab': tab, 'count': len(selected), 'operations': selected,
              'limit': 'Recorte de sessão Portal; não valida replay HTTP/SDK nem todos os filtros. Substitua datas/IDs apenas pela semântica do endpoint.'}
    if tab == 'activeMessages':
        result['gap'] = 'Nova UI redirecionou; ver overview com --contains active-messages para métricas efetivamente observadas.'
    elif tab == 'dataExtractor':
        result['side_effect'] = 'Abrir a tela regravou automaticamente bucket de relatórios. Evite abrir essa tela durante inspeções com escopo somente leitura. Geração de jobs não ensaiada.'
    if not selected:
        result['empty_means'] = 'Nenhuma receita correspondente neste recorte; não significa zero métricas, ausência de capacidade ou de permissão.'
    return result


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    data = json.loads((ROOT / 'knowledge/observations/analytics-by-tab.json').read_text(encoding='utf-8'))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--list', action='store_true')
    p.add_argument('--tab', choices=list(data['tabs']))
    p.add_argument('--contains')
    p.add_argument('--schemas', action='store_true')
    a = p.parse_args()
    if a.list:
        result = {k: {'observed_operations': len(v['operations'])} for k, v in data['tabs'].items()}
    elif a.tab:
        result = select(data, a.tab, a.contains, a.schemas)
    else:
        p.error('Escolha --tab ou --list.')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
