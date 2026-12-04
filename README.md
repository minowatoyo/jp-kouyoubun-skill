# kouyoubun-skill

文化審議会建議「公用文作成の考え方」（令和 4 年 1 月 7 日）に沿って、日本語の文書を書く・書き直す・点検する、Claude Code 用のスキルです。

**状態**: 設計と参照資料まで完成。点検スクリプト（`scripts/kouyoubun_lint.py`）とテストは、未実装です（仕様は `kouyoubun/DESIGN.md`）。スクリプトが無くても、スキルは、手順 2（読んで確かめる）だけで動きます。

## 使い方

`kouyoubun/` を、使うプロジェクトの `.claude/skills/` に置きます。

```
.claude/skills/kouyoubun/SKILL.md
```

「公用文で書き直して」「この文書を点検して」などと頼むと、起動します。

## 中身

| ファイル | 内容 |
|---|---|
| `kouyoubun/SKILL.md` | 手順、三つの型（原則型・標準型・やさしい型）、書くときの基準 |
| `kouyoubun/references/hyoki.md` | 表記の規則（漢字・仮名、送り仮名、外来語、数字、符号） |
| `kouyoubun/references/yougo.md` | 用語の規則（法令用語、専門用語、外来語、曖昧さ、冗長さ、敬語、配慮） |
| `kouyoubun/references/bun-kousei.md` | 考え方、文体、標題・見出し、文の書き方、構成 |
| `kouyoubun/references/kengi.md` | 建議の全文（PDF のテキスト層と照合した書き起こし） |
| `kouyoubun/references/kaisetsu.md` | 解説の全文（機械整形。表の列と縦書きの図に崩れあり） |
| `kouyoubun/references/kunrei.md` | 訓令「公用文における漢字使用等について」の本文 |
| `kouyoubun/scripts/joyo.txt` | 常用漢字表の字種 2,136 字 |
| `kouyoubun/DESIGN.md` | 設計と、点検スクリプトの仕様 |

## 出典（取得日 2026-12-04）

- 建議・解説: 文化審議会「公用文作成の考え方（建議）」令和 4 年 1 月 7 日
  https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93651301_01.pdf
- 訓令: 「公用文における漢字使用等について」平成 22 年内閣訓令第 1 号
  https://www.bunka.go.jp/kokugo_nihongo/sisaku/joho/joho/kijun/sanko/koyobun/pdf/kunrei.pdf
- 常用漢字の一覧: npm `joyo-kanji` 0.2.1（MIT。James K Nelson。x0213.org の一覧に基づく）。「常用漢字表」（平成 22 年内閣告示第 2 号）の通用字体 2,136 字

## 注意

- **非公式の整形版です。** 政府・文化庁が作成・配布したものではありません。条文の正確な文言は、出典の原本で確かめてください。
- `kengi.md` と `kunrei.md` は、原文の書き起こしです（ヘッダ・ページ番号・振り仮名などを除く）。`kaisetsu.md` は、機械整形のため、崩れた所があります。
- `hyoki.md`・`yougo.md`・`bun-kousei.md` は、建議と解説を読んで整理したものです。項番（例: Ⅰ-4-ケ）は、建議の番号に対応します。
- 公開（public）にする前に、出典の利用条件（政府標準利用規約など）を確かめてください。
