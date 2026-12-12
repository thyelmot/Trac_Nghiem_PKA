"""Convert downloaded primary-source quizzes without inferring any answers."""
import json
import re
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Ngan_Hang_Cau_Hoi'
MERGED_SUBJECTS = {'LỊCH SỬ ĐẢNG CỘNG SẢN VIỆT NAM', 'TƯ TƯỞNG HỒ CHÍ MINH'}


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ('br', 'p', 'div', 'li', 'tr'):
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('p', 'div', 'li', 'tr'):
            self.parts.append('\n')


def text(value):
    parser = PlainText()
    parser.feed(value)
    return '\n'.join(line.strip() for line in ''.join(parser.parts).replace('\xa0', ' ').splitlines() if line.strip())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def normalized(value):
    return re.sub(r'\W+', ' ', unicodedata.normalize('NFC', value).casefold()).strip()


def question_key(q):
    return normalized(q['question']), tuple(sorted(normalized(v) for v in q['options'].values()))


def finalize_bank(report):
    additions = json.loads((ROOT / 'sources/local_additions.json').read_text())
    seen = {subject: set() for subject in MERGED_SUBJECTS}
    totals, special = Counter(), []
    for entry in report:
        path = OUT / entry['file']
        questions = json.loads(path.read_text())
        local = [item['question'] for item in additions if item['file'] == entry['file']]
        questions.extend(local)
        kept = []
        for q in questions:
            if entry['subject'] in MERGED_SUBJECTS:
                key = question_key(q)
                if key in seen[entry['subject']]:
                    continue
                seen[entry['subject']].add(key)
            q['id'] = len(kept) + 1
            kept.append(q)
            totals['MSQ' if isinstance(q['correctAnswer'], list) else 'MCQ'] += 1
            if isinstance(q['correctAnswer'], list):
                special.append(dict(file=entry['file'], id=q['id'], type='multiple_select', question=q['question']))
        entry['downloaded_question_count'] = entry['question_count']
        entry['local_added_count'] = len(local)
        entry['duplicate_removed_count'] = len(questions) - len(kept)
        entry['question_count'] = len(kept)
        save(path, kept)
    save(ROOT / 'sources/special_cases.json', special)
    return dict(totals)


def convert():
    manifest = json.loads((ROOT / 'sources/manifest.json').read_text())
    assets, report, special = [], [], []
    totals = Counter()
    for entry in manifest:
        quiz = json.loads((ROOT / 'sources/raw' / (entry['quiz_id'] + '.json')).read_text())['data']['quiz']
        assert quiz['_id'] == entry['quiz_id']
        chapter = entry['chapter'].lower().replace('chương ', 'chuong').replace(' ', '_')
        filename = Path(entry['subject']) / (chapter + '.json')
        questions = []
        excluded = 0
        for index, original in enumerate(quiz['info']['questions'], 1):
            s = original['structure']
            assert original['type'] in ('MCQ', 'MSQ', 'OPEN')
            options = {}
            for i, option in enumerate(s.get('options', [])):
                letter = chr(65 + i)
                options[letter] = re.sub(r'^' + letter + r'[.)]\s*', '', text(option.get('text', '')))
            answer = s.get('answer')
            no_answer = s.get('settings', {}).get('hasCorrectAnswer') is False
            if no_answer:
                assert answer in (None, -1)
                answer = None
            elif original['type'] == 'MCQ':
                assert type(answer) is int and 0 <= answer < len(options)
                answer = chr(65 + answer)
            elif original['type'] == 'MSQ':
                assert isinstance(answer, list) and answer and all(type(a) is int and 0 <= a < len(options) for a in answer)
                answer = [chr(65 + a) for a in answer]
            else:
                assert answer is None
            if answer is None:
                excluded += 1
                continue
            q = dict(id=len(questions) + 1, question=text(s['query']['text']), options=options, correctAnswer=answer)
            assert q['question'] and all(options.values())
            if original['type'] != 'MCQ' or no_answer:
                q['questionType'] = 'ungraded' if no_answer and original['type'] == 'MCQ' else ('multiple_select' if original['type'] == 'MSQ' else 'open')
                special.append(dict(file=str(filename), id=q['id'], type=q['questionType'], question=q['question']))
            for slot, content in [('question', s['query'])] + list(zip(options, s.get('options', []))):
                assert not content.get('hasMath'), (filename, index, 'math needs handling')
                for media_index, media in enumerate(content.get('media', []), 1):
                    assert media['type'] == 'image', media
                    image = Path('images') / entry['quiz_id'] / f'{index}_{slot}_{media_index}.webp'
                    q.setdefault('images', []).append(dict(target=slot, path=image.as_posix(), url=media['url']))
                    assets.append(dict(path=image.as_posix(), url=media['url']))
            questions.append(q)
            totals[original['type']] += 1
        assert len(questions) + excluded == entry['question_count']
        save(OUT / filename, questions)
        # Read back the actual output and check IDs, answers, and source count.
        actual = json.loads((OUT / filename).read_text())
        assert actual == questions and [q['id'] for q in actual] == list(range(1, len(actual) + 1))
        report.append(dict(entry, file=str(filename), source_question_count=entry['question_count'],
                           question_count=len(questions), excluded_question_count=excluded))
        print(filename, len(questions))
    assert len(report) == 44 and sum(e['source_question_count'] for e in report) == 2384
    assert sum(e['excluded_question_count'] for e in report) == 6
    assert sum(e['question_count'] for e in report) == 2378
    save(ROOT / 'sources/assets.json', assets)
    totals = finalize_bank(report)
    save(ROOT / 'sources/conversion_report.json', dict(totals=totals, files=report))
    print('TOTAL', dict(totals), 'images', len(assets))


if __name__ == '__main__':
    assert text('<p>A &lt; B &amp; C &gt; D</p><p>=IF(A1&gt;0;1;0)</p>') == 'A < B & C > D\n=IF(A1>0;1;0)'
    convert()
