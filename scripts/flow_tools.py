"""Read-only summaries/diffs for Builder JSON. No minification or external SDK dependency."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ACTION_LISTS = ('$enteringCustomActions', '$leavingCustomActions', '$localCustomActions', '$afterStateChangedActions')


def read_document(path):
    raw = Path(path).read_bytes()
    doc = json.loads(raw.decode('utf-8-sig'))
    return normalize_document(doc), hashlib.sha256(raw).hexdigest()


def normalize_document(doc):
    if not isinstance(doc, dict) or not doc:
        raise ValueError('Esperado objeto não vazio de export ou estados do Builder.')
    if 'flow' in doc:
        if not isinstance(doc['flow'], dict):
            raise ValueError('flow precisa ser um mapa de estados.')
        value = doc
    elif all(isinstance(v, dict) and any(k in v for k in ('$contentActions', '$defaultOutput', 'root')) for v in doc.values()):
        value = {'flow': doc}
    else:
        raise ValueError('Formato não reconhecido. Runtime compilado, configuration e export Builder são documentos diferentes.')
    if not all(isinstance(v, dict) for v in value['flow'].values()):
        raise ValueError('Cada estado deve ser objeto.')
    return value


def object_list(state, field):
    value = state.get(field)
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(x, dict) for x in value):
        raise ValueError(f'{field} precisa ser uma lista de objetos.')
    return value


def summarize(doc, state_id=None):
    flow = doc['flow']
    if state_id is not None and state_id not in flow:
        raise ValueError(f'Bloco inexistente: {state_id}')
    rows = []
    for key, state in flow.items():
        if state_id is not None and key != state_id:
            continue
        wraps = object_list(state, '$contentActions')
        actions = [x['action'] for x in wraps if isinstance(x.get('action'), dict)]
        inputs = [x['input'] for x in wraps if isinstance(x.get('input'), dict)]
        outputs = object_list(state, '$conditionOutputs')
        if isinstance(state.get('$defaultOutput'), dict):
            outputs += [state['$defaultOutput']]
        rows.append({'id': key, 'title': state.get('$title'), 'root': state.get('root') is True,
            'position': state.get('$position'),
            'content': [{'action': x.get('type'), 'mime': (x.get('settings') or {}).get('type') if isinstance(x.get('settings'), dict) else None, 'conditional': bool(x.get('conditions'))} for x in actions],
            'inputs': [{'variable': x.get('variable'), 'bypass': x.get('bypass')} for x in inputs],
            'actions': {slot: [a.get('type') for a in object_list(state, slot)] for slot in ACTION_LISTS if state.get(slot)},
            'outputs': [{'target': x.get('stateId'), 'conditional': bool(x.get('conditions')),
                         'dynamic': '{{' in str(x.get('stateId', '')),
                         'exists_locally': x.get('stateId') in flow if isinstance(x.get('stateId'), str) else False} for x in outputs]})
    return {'documents_present': list(doc), 'blocks_total': len(flow), 'states': rows,
            'limit': 'Resumo estrutural; conteúdo, código e valores de configuração omitidos. Não prova semântica ou runtime.'}


def changed_keys(before, after):
    return sorted(k for k in before.keys() | after.keys() if (k in before) != (k in after) or before.get(k) != after.get(k))


def compare(before, after):
    bf, af = before['flow'], after['flow']
    states = {'added': sorted(af.keys() - bf.keys()), 'removed': sorted(bf.keys() - af.keys()),
              'changed': {k: changed_keys(bf[k], af[k]) for k in sorted(bf.keys() & af.keys()) if bf[k] != af[k]}}
    docs = {}
    for key in sorted((before.keys() | after.keys()) - {'flow'}):
        if key not in before or key not in after:
            docs[key] = {'presence': 'only-after' if key not in before else 'only-before'}
        elif before[key] != after[key]:
            docs[key] = {'changed': True}
            if isinstance(before[key], dict) and isinstance(after[key], dict):
                docs[key]['keys'] = changed_keys(before[key], after[key])
    return {'equal': before == after, 'states': states, 'other_documents': docs,
            'limit': 'Diferença de documentos completos, sem imprimir valores. Documento ausente no export não é instrução para excluí-lo remotamente.'}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    ins = sub.add_parser('inspect'); ins.add_argument('file', type=Path); ins.add_argument('--state')
    dif = sub.add_parser('diff'); dif.add_argument('before', type=Path); dif.add_argument('after', type=Path)
    a = p.parse_args()
    try:
        if a.command == 'inspect':
            doc, digest = read_document(a.file)
            result = {'sha256': digest, **summarize(doc, a.state)}
        else:
            before, bh = read_document(a.before); after, ah = read_document(a.after)
            result = {'before_sha256': bh, 'after_sha256': ah, **compare(before, after)}
    except (ValueError, OSError, TypeError) as e:
        p.error(str(e))
    print(json.dumps({'mode': 'offline-read-only', **result}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
