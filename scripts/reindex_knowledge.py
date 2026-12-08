"""Rebuild local search from existing sanitized files, without fetching docs or reading private collection."""
import argparse
import json
import sys
from pathlib import Path

from build_knowledge import ROOT, KNOW, search_index


def reindex():
    snapshot = KNOW / 'docs/index.json'
    references = KNOW / 'docs/references.json'
    docs = json.loads((snapshot if snapshot.is_file() else references).read_text(encoding='utf-8'))
    postman = KNOW / 'postman/index.json'
    post = json.loads(postman.read_text(encoding='utf-8')) if postman.is_file() else []
    missing = [row['file'] for row in docs if row.get('file') and not (ROOT / row['file']).is_file()]
    if missing:
        raise ValueError(f'Snapshot incompleto: {len(missing)} seções ausentes; índice não reconstruído.')
    search_index(docs, post)
    return {'mode': 'offline-index', 'documentation_sections': len(docs), 'postman_requests': len(post),
            'local_references': sum(len(list((KNOW / folder).glob(pattern))) for folder, pattern in
                                    [('guides', '*.md'), ('observations', '*.md'), ('observations', '*.json')]),
            'search_index': 'knowledge/search.sqlite3', 'research_archive_indexed': False}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.parse_args()
    try:
        print(json.dumps(reindex(), ensure_ascii=False))
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
