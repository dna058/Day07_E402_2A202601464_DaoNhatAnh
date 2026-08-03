import csv, re
from pathlib import Path

D = Path('data/k4_ecommerce')
REQ = ['doc_id', 'title', 'source_url', 'retrieved_at', 'document_version']
mds = sorted(D.glob('*.md'))
rows = list(csv.DictReader(open(D / 'sources.csv', encoding='utf-8')))
ids, roles = [], {}
KEY = 'customer_role'

for p in mds:
    content = p.read_text(encoding='utf-8')
    parts = content.split('---')
    fm_text = parts[1] if len(parts) >= 2 else ''
    fm = dict(re.findall(r'^(\w+):\s*(.+)$', fm_text, re.M))
    ids.append(fm.get('doc_id'))
    roles[fm.get(KEY)] = roles.get(fm.get(KEY), 0) + 1
    ok = all(k in fm for k in REQ) and KEY in fm and fm.get('doc_id') == p.stem
    status = "OK" if ok else "THIEU METADATA"
    print(f'{p.name:50} {status}')

print('so file :', len(mds), '(can 5-10)')
csv_ids = sorted(r['doc_id'] for r in rows)
match = 'khop' if csv_ids == sorted(ids) else 'LECH'
print('csv     :', match)
print(KEY, ':', roles)
