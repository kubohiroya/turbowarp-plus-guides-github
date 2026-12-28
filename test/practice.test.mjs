// Runs every practice project with the inputs its conversation asks for, and checks the results the conversation tells.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {test} from 'node:test';
import YAML from 'yaml';
const VM = createRequire(import.meta.url)('scratch-vm');

const cases = {
    repository: [[{}, '友だちには404と表示される'], [{edit2: 'した'}, '招待した人だけ見られる'], [{edit2: 'した', edit: 'Public'}, 'だれでも見られる']],
    readme: [[{}, 'あと足りない項目：2'], [{edit: '遊び方', edit2: '作者と素材'}, 'はじめての人にも伝わる']],
    license: [[{}, '改造して配る前に作者の許可が必要'], [{edit: 'MIT'}, '著作権表示と許諾文を残せば改造して配れる'],
        [{edit: 'MPL-2.0'}, '配るときは変更したファイルのソースも同じ条件で公開']],
    template: [[{}, '元の作品へ変更を提案しやすい'], [{edit: 'テンプレート'}, '新しい作品を始めやすい']],
    release: [[{}, 'v1.2.4'], [{edit: '機能追加'}, 'v1.3.0'], [{edit: '互換性なし'}, 'v2.0.0']],
    pages: [[{}, '作品のページが見つからない'], [{edit: '/docs'}, '作品のページが表示される']],
    wiki: [[{}, 'README'], [{edit: '長い攻略資料'}, 'Wiki'], [{edit: '直したい不具合'}, 'Issue']],
    rules: [[{}, 'マージできない：承認が足りない'], [{edit: '1'}, 'マージできない：検査が通っていない'], [{edit: '1', edit2: '成功'}, 'マージできる']],
    ssh: [[{}, 'Permission denied (publickey)'], [{edit: '鍵A'}, '接続できる']],
    education: [[{}, '在学を示す書類を用意する'], [{edit: '用意した'}, '申請の準備ができた']]
};

const lessons = JSON.parse(await readFile('story/course.json', 'utf8')).lessons.map(({id}) => id.replace(/^github-/u, ''));
// Load everything before the first test: --test-force-exit does not wait for files read between tests.
// The English edition runs the same cases with the wording of its translation.
const read = async name => YAML.parse(await readFile(`story/locales/en/${name}.yml`, 'utf8')).strings.map(({ja, en}) => [ja, en]);
const common = await read('common');
const wording = new Map(await Promise.all(lessons.map(async id => [id, await read('github-' + id)])));
test('every lesson has its cases', () => assert.deepEqual(Object.keys(cases), lessons));
function english(id) {
    const words = new Map([...common, ...wording.get(id)]);
    // One result is joined with a number: 「あと足りない項目：2」
    return text => words.get(text) ?? text.replace(/^(.+：)(\d+)$/u, (_, label, n) => words.get(label) + n);
}

for (const folder of ['docs', 'docs/en']) for (const [id, original] of Object.entries(cases)) test(`${folder}: ${id}`, async () => {
    const say = folder === 'docs' ? text => text : english(id);
    const runs = original.map(([edits, expected]) =>
        [Object.fromEntries(Object.entries(edits).map(([block, value]) => [block, say(value)])), say(expected)]);
    for (const [edits, expected] of runs) {
        const vm = new VM();
        await vm.loadProject(await readFile(`${folder}/practice/${id}.sb3`));
        const sprite = vm.runtime.targets.find(target => !target.isStage);
        for (const [block, value] of Object.entries(edits)) {
            const input = sprite.blocks.getBlock(sprite.blocks.getBlock(block).inputs.VALUE.block);
            input.fields.TEXT.value = value;
        }
        sprite.blocks.resetCache();
        vm.greenFlag();
        for (let i = 0; i < 20; i++) vm.runtime._step();
        const result = Object.values(vm.runtime.getTargetForStage().variables).find(({name}) => name === say('結果'));
        assert.equal(String(result.value), expected, JSON.stringify(edits));
        vm.quit?.();
    }
});
