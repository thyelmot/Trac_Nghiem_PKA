"""Download each quiz linked in the supplied sheet, in sheet order."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'sources'
sheet = json.loads((SOURCE / 'spreadsheet.json').read_text())
subject = None
manifest = []
for row in sheet['sheets'][0]['data'][0]['rowData']:
    cells = row.get('values', [])
    if len(cells) < 2 or 'quizizz.com/admin/quiz/' not in cells[1].get('hyperlink', ''):
        continue
    subject = cells[0].get('formattedValue') or subject
    assert subject
    chapter = cells[1]['formattedValue']
    url = cells[1]['hyperlink']
    quiz_id = re.search(r'/quiz/([a-f0-9]+)', url)[1]
    raw = SOURCE / 'raw' / (quiz_id + '.json')
    raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                        '--retry', '2', '--max-time', '40',
                        'https://wayground.com/_api/main/quiz/' + quiz_id,
                        '-o', str(raw)], check=True)
    data = json.loads(raw.read_text())
    assert data.get('success'), (url, data.get('message'))
    info = data['data']['quiz']['info']
    assert info['questions'], url
    entry = dict(subject=subject, chapter=chapter, url=url, quiz_id=quiz_id,
                 source_title=info['name'], question_count=len(info['questions']))
    manifest.append(entry)
    (SOURCE / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(subject, chapter, len(info['questions']), flush=True)

assert len(manifest) == 44, len(manifest)
