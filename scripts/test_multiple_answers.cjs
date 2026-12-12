const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'app/index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const element = () => ({ style: {}, classList: { add() {}, remove() {} } });
const context = vm.createContext({
    assert, console,
    document: { documentElement: element(), getElementById: element },
    localStorage: { getItem() { return null; } },
    window: { addEventListener() {} }
});
vm.runInContext(script, context);
vm.runInContext(`
    assert(isCorrectAnswer(['C', 'B'], ['B', 'C']));
    assert(!isCorrectAnswer(['B'], ['B', 'C']));
    assert(!isCorrectAnswer(['A', 'B', 'C'], ['B', 'C']));
    assert(!isCorrectAnswer(null, ['B', 'C']));
    assert(isCorrectAnswer('A', 'A'));
    assert(!isCorrectAnswer('B', 'A'));

    // Exercise actual selection, confirmation and retry state transitions.
    loadQuestion = () => {};
    renderQuestionNavigator = () => {};
    activeQuestions = [{correctAnswer: ['B', 'C']}, {correctAnswer: 'D'}];
    userAnswers = [null, null];
    submitMultipleAnswer();
    assert.equal(userAnswers[0], null);
    selectAnswer('B');
    selectAnswer('C');
    assert.equal(userAnswers[0], null);
    selectAnswer('C');
    assert.equal(draftAnswers[0].join(','), 'B');
    selectAnswer('C');
    submitMultipleAnswer();
    assert(isCorrectAnswer(userAnswers[0], ['B', 'C']));
    selectAnswer('A');
    assert(isCorrectAnswer(userAnswers[0], ['B', 'C']));
    currentQIndex = 1;
    selectAnswer('A');
    assert.equal(userAnswers[1], 'A');
    roundNumber = 2; // Avoid writing study statistics during this check.
    evaluateRound();
    assert.equal(wrongQsForNextRound.length, 1);
    assert.equal(wrongQsForNextRound[0].correctAnswer, 'D');
    continueToNextRound();
    assert.equal(userAnswers[0], null);
    assert.equal(Object.keys(draftAnswers).length, 0);
`, context);

const catalog = vm.runInContext('SUBJECTS_DATA', context);
let total = 0, multiple = 0;
for (const subject of Object.values(catalog)) {
    for (const chapter of subject.chapters) {
        const questions = JSON.parse(fs.readFileSync(path.join(root, 'app', chapter.file), 'utf8'));
        total += questions.length;
        multiple += questions.filter(q => Array.isArray(q.correctAnswer)).length;
        const grade = vm.runInContext('isCorrectAnswer', context);
        for (const q of questions.filter(q => Array.isArray(q.correctAnswer))) {
            assert(grade([...q.correctAnswer].reverse(), q.correctAnswer));
            assert(!grade(q.correctAnswer.slice(1), q.correctAnswer));
            const extra = Object.keys(q.options).find(key => !q.correctAnswer.includes(key));
            if (extra) assert(!grade([...q.correctAnswer, extra], q.correctAnswer));
        }
    }
}
assert.equal(total, 2381);
assert.equal(multiple, 16);
console.log('PASS: exact-set grading, draft/confirm/lock/retry, all 9 subjects and 16 multiple-select questions.');
