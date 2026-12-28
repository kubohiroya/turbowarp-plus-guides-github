# プラとモコのGitHub活用講座

リポジトリの作成から公開、共同制作まで、GitHubの機能を小さな実習で確かめる全10単元の講座です。
Issueからブランチ、プルリクエスト、マージまでの流れは [Git教室](https://kubohiroya.github.io/turbowarp-plus-guides-git/talk-lessons/) で扱います。

| 編 | 単元 |
|---|---|
| はじめる | 1 リポジトリを作る、2 READMEを書く、3 ライセンスを選ぶ、4 テンプレートから始める |
| 公開する | 5 リリースで配る、6 Pagesで見せる、7 Wikiにまとめる |
| 一緒に使う | 8 仲間とルールを決める、9 SSH鍵を使う、10 学生向けの特典を申し込む |

各単元は「動機 → 機能 → 使い方 → 補足」の会話、GitHubのしくみを単純にしたブロックの実習、確認問題と応用課題からなります。
実習はGitHubに接続しません。料金プラン、申請の条件、画面の名前は変わるので、会話のリンクから公式文書を確かめてください。

## 編集とビルド

- 会話: `story/lessons/*.k4.yml`、到達目標とリンク: `story/lessons/*.presentation.json`
- 確認問題と課題: `story/activities.json`
- 参考文献の案内: `docs/references.html`（手書き。各ページの目次には `story/course.json` の `extras` から載ります）。文献の一覧はGit教室の [参考文献](https://kubohiroya.github.io/turbowarp-plus-guides-git/references.html) にあります。
- 実習: `scripts/practice.py`（`docs/practice/*.sb3` を生成）。値や結果を変えたら、会話と `test/practice.test.mjs` も直します。

## 英語版

`docs/en/` は日本語の正本から生成します。編集するのは訳文だけです。

- `story/locales/en/github-*.yml`: 単元ごとの訳。`strings` は題名、到達目標、確認問題、実習の変数名や値、`lines` は会話です。
- `story/locales/en/common.yml`: 全単元に共通する言葉、`course.yml`: 講座の題名と概要
- `story/locales/en/pages/references.html`: 参考文献の案内（手書き）

どの項目にも原文 `ja` と訳文 `en` を書きます。日本語の原文を変えたのに訳を直していないと、ビルドが止まります。`npm run check:locales` は、日本語版とのブロック構造の一致、残った日本語、リンクを検査します。

Node.js 24 と Python 3.12 を使います。

```sh
npm ci --ignore-scripts
npm run build
npm test
npm run check:locales
npm run check:chapter-scroll
```
