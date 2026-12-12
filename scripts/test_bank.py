"""Check final bank, legacy coverage and retained local additions."""
import json
from pathlib import Path
from convert_quizzes import ROOT, OUT, MERGED_SUBJECTS, question_key

report = json.loads((ROOT / 'sources/conversion_report.json').read_text())
merge = json.loads((ROOT / 'sources/merge_report.json').read_text())
bank = {}
for entry in report['files']:
    questions = json.loads((OUT / entry['file']).read_text())
    assert len(questions) == entry['question_count']
    assert [q['id'] for q in questions] == list(range(1, len(questions) + 1))
    for q in questions:
        assert q['question'] and q['correctAnswer']
        answers = q['correctAnswer'] if isinstance(q['correctAnswer'], list) else [q['correctAnswer']]
        assert all(answer in q['options'] for answer in answers)
        for image in q.get('images', []):
            assert (OUT / image['path']).is_file()
    bank[entry['file']] = questions
assert len(bank) == 44 and sum(map(len, bank.values())) == 2381
assert sum(isinstance(q['correctAnswer'], list) for qs in bank.values() for q in qs) == 16
for subject in MERGED_SUBJECTS:
    keys = [question_key(q) for file, qs in bank.items() if Path(file).parts[0] == subject for q in qs]
    assert len(keys) == len(set(keys)), subject
assert len(merge['records']) == 412
assert sum(r['action'] == 'add' for r in merge['records']) == 5
for record in merge['records']:
    assert any(q['id'] == record['target_id'] for q in bank[record['target_file']]), record
for addition in json.loads((ROOT / 'sources/local_additions.json').read_text()):
    assert any(question_key(q) == question_key(addition['question']) and
               q['correctAnswer'] == addition['question']['correctAnswer']
               for q in bank[addition['file']]), addition
assert not (ROOT / 'MOT').exists()
print('PASS: 2381 questions, 44 files, all 412 legacy questions accounted for, 5 additions retained, no duplicate signatures in merged subjects.')
