"""Generates the editable practice project of each lesson. Each one is a small model of a GitHub rule."""
from hashlib import md5
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import json

OUT = Path(__file__).resolve().parent.parent / 'docs/practice'
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
       '<rect x="4" y="10" width="56" height="44" rx="8" fill="#5937a6"/>'
       '<path d="M14 24h36M14 34h36M14 44h20" stroke="#fff" stroke-width="4"/></svg>')
BACK = '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" fill="#f4f6fb"/></svg>'


class Var(str):
    """The name of a variable whose value a block reads."""


def put(name, value, key=None): return ('set', name, value, key)
def when(name, value, yes, no=()): return ('if', ('=', name, value), list(yes), list(no))
def less(a, b, yes, no=()): return ('if', ('<', a, b), list(yes), list(no))
def result(text): return put('結果', text)
def join(a, b): return ('join', a, b)
def add(a, b): return ('add', a, b)


class Project:
    def __init__(self, ident, shown):
        self.ident, self.shown, self.blocks, self.vars = ident, shown, {}, {}

    def var(self, name):
        return self.vars.setdefault(name, f'{self.ident}-v{len(self.vars) + 1}')

    def block(self, opcode, parent, key=None, **fields):
        key = key or f'b{len(self.blocks) + 1}'
        assert key not in self.blocks, key
        self.blocks[key] = dict(opcode=opcode, next=None, parent=parent, inputs={}, fields=fields, shadow=False, topLevel=False)
        return key

    def value(self, value, parent):
        if isinstance(value, Var):
            return [3, [12, str(value), self.var(value)], [10, '']]
        if isinstance(value, tuple):
            kind, a, b = value
            key = self.block({'join': 'operator_join', 'add': 'operator_add'}[kind], parent)
            names = {'join': ('STRING1', 'STRING2'), 'add': ('NUM1', 'NUM2')}[kind]
            for name, part in zip(names, (a, b)):
                self.blocks[key]['inputs'][name] = self.value(part, key)
            return [3, key, [10, '']]
        return [1, [10, str(value)]]

    def chain(self, steps, parent):
        first = None
        for step in steps:
            if step[0] == 'set':
                _, name, value, key = step
                key = self.block('data_setvariableto', parent, key, VARIABLE=[name, self.var(name)])
                self.blocks[key]['inputs']['VALUE'] = self.value(value, key)
            elif step[0] == 'say':
                key = self.block('looks_say', parent)
                self.blocks[key]['inputs']['MESSAGE'] = self.value(step[1], key)
            else:
                _, (op, a, b), yes, no = step
                key = self.block('control_if_else' if no else 'control_if', parent)
                test = self.block({'=': 'operator_equals', '<': 'operator_lt'}[op], key)
                self.blocks[test]['inputs'] = {'OPERAND1': self.value(Var(a), test), 'OPERAND2': self.value(b, test)}
                self.blocks[key]['inputs']['CONDITION'] = [2, test]
                self.blocks[key]['inputs']['SUBSTACK'] = [2, self.chain(yes, key)]
                if no:
                    self.blocks[key]['inputs']['SUBSTACK2'] = [2, self.chain(no, key)]
            if first is None:
                first = key
            else:
                self.blocks[parent]['next'] = key
            parent = key
        return first

    def write(self, steps):
        flag = self.block('event_whenflagclicked', None, 'flag')
        self.blocks[flag].update(topLevel=True, x=32, y=40)
        self.blocks[flag]['next'] = self.chain([*steps, ('say', Var('結果'))], flag)
        files = {}

        def costume(svg, name, x, y):
            ident = md5(svg.encode()).hexdigest()
            files[ident + '.svg'] = svg
            return dict(assetId=ident, name=name, md5ext=ident + '.svg', dataFormat='svg', bitmapResolution=1,
                        rotationCenterX=x, rotationCenterY=y)
        common = dict(lists={}, broadcasts={}, comments={}, currentCostume=0, sounds=[], volume=100)
        stage = dict(isStage=True, name='Stage', variables={i: [n, ''] for n, i in self.vars.items()}, blocks={},
                     costumes=[costume(BACK, '背景', 240, 180)], layerOrder=0, tempo=60, videoTransparency=50,
                     videoState='on', textToSpeechLanguage=None, **common)
        sprite = dict(isStage=False, name='GitHubの実習', variables={}, blocks=self.blocks,
                      costumes=[costume(SVG, 'リポジトリ', 32, 32)], layerOrder=1, visible=True, x=-150, y=-90, size=100,
                      direction=90, draggable=False, rotationStyle='all around', **common)
        monitors = [dict(id=self.vars[name], mode='default', opcode='data_variable', params={'VARIABLE': name},
                         spriteName=None, value='', width=0, height=0, x=5, y=5 + 27 * i, visible=True,
                         sliderMin=0, sliderMax=100, isDiscrete=True) for i, name in enumerate(self.shown)]
        files['project.json'] = json.dumps(dict(targets=[stage, sprite], monitors=monitors, extensions=[],
            meta=dict(semver='3.0.0', vm='0.2.0', agent='turbowarp-plus-guides-github')), ensure_ascii=False)
        OUT.mkdir(parents=True, exist_ok=True)
        with ZipFile(OUT / f'{self.ident}.sb3', 'w') as archive:
            for name, data in sorted(files.items()):
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                archive.writestr(info, data)


LABS = {
    'repository': (['公開範囲', '招待', '結果'], [
        put('公開範囲', 'Private', 'edit'), put('招待', 'していない', 'edit2'),
        when('公開範囲', 'Public', [result('だれでも見られる')], [
            when('招待', 'した', [result('招待した人だけ見られる')], [result('友だちには404と表示される')])])]),
    'readme': (['1行目', '2行目', '3行目', '足りない数', '結果'], [
        put('1行目', '作品名'), put('2行目', 'まだ', 'edit'), put('3行目', 'まだ', 'edit2'), put('足りない数', 2),
        when('2行目', '遊び方', [put('足りない数', add(Var('足りない数'), -1))]),
        when('3行目', '作者と素材', [put('足りない数', add(Var('足りない数'), -1))]),
        when('足りない数', 0, [result('はじめての人にも伝わる')], [result(join('あと足りない項目：', Var('足りない数')))])]),
    'license': (['ライセンス', '結果'], [
        put('ライセンス', 'なし', 'edit'), result('この実習にない名前。原文を読もう'),
        when('ライセンス', 'なし', [result('改造して配る前に作者の許可が必要')]),
        when('ライセンス', 'MIT', [result('著作権表示と許諾文を残せば改造して配れる')]),
        when('ライセンス', 'MPL-2.0', [result('配るときは変更したファイルのソースも同じ条件で公開')])]),
    'template': (['作り方', '最初の履歴', '結果'], [
        put('作り方', 'フォーク', 'edit'), put('最初の履歴', '不明'), result('「フォーク」か「テンプレート」を入れよう'),
        when('作り方', 'フォーク', [put('最初の履歴', '元の履歴をすべて引き継ぐ'), result('元の作品へ変更を提案しやすい')]),
        when('作り方', 'テンプレート', [put('最初の履歴', 'コミット1個から始まる'), result('新しい作品を始めやすい')])]),
    'release': (['変更の種類', 'メジャー', 'マイナー', 'パッチ', '結果'], [
        put('変更の種類', '修正', 'edit'), put('メジャー', 1), put('マイナー', 2), put('パッチ', 3),
        when('変更の種類', '修正', [put('パッチ', add(Var('パッチ'), 1))]),
        when('変更の種類', '機能追加', [put('マイナー', add(Var('マイナー'), 1)), put('パッチ', 0)]),
        when('変更の種類', '互換性なし', [put('メジャー', add(Var('メジャー'), 1)), put('マイナー', 0), put('パッチ', 0)]),
        result(join('v', join(Var('メジャー'), join('.', join(Var('マイナー'), join('.', Var('パッチ')))))))]),
    'pages': (['公開するフォルダー', 'index.htmlの場所', '結果'], [
        put('公開するフォルダー', '/', 'edit'), put('index.htmlの場所', '/docs'),
        when('公開するフォルダー', Var('index.htmlの場所'), [result('作品のページが表示される')],
             [result('作品のページが見つからない')])]),
    'wiki': (['書きたいこと', '結果'], [
        put('書きたいこと', '最初の説明', 'edit'), result('READMEかWikiかIssueか、理由を付けて選ぼう'),
        when('書きたいこと', '最初の説明', [result('README')]),
        when('書きたいこと', '長い攻略資料', [result('Wiki')]),
        when('書きたいこと', '直したい不具合', [result('Issue')])]),
    'rules': (['承認の数', '必要な承認', '検査', '結果'], [
        put('必要な承認', 1), put('承認の数', 0, 'edit'), put('検査', '失敗', 'edit2'),
        less('承認の数', Var('必要な承認'), [result('マージできない：承認が足りない')], [
            when('検査', '成功', [result('マージできる')], [result('マージできない：検査が通っていない')])])]),
    'ssh': (['手元の秘密鍵', 'GitHubの公開鍵', '結果'], [
        put('手元の秘密鍵', '鍵A'), put('GitHubの公開鍵', '鍵B', 'edit'),
        when('GitHubの公開鍵', Var('手元の秘密鍵'), [result('接続できる')], [result('Permission denied (publickey)')])]),
    'education': (['在学', '年齢', '証明', '結果'], [
        put('在学', 'している'), put('年齢', 15), put('証明', 'まだ', 'edit'),
        when('在学', 'している', [
            less('年齢', 13, [result('13歳になってから申し込む')], [
                when('証明', '用意した', [result('申請の準備ができた')], [result('在学を示す書類を用意する')])])],
            [result('学生としては申し込めない')])]),
}

if __name__ == '__main__':
    for ident, (shown, steps) in LABS.items():
        Project(ident, shown).write(steps)
