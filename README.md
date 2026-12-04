# kouyoubun-skill

文化審議会建議「公用文作成の考え方」（令和 4 年 1 月 7 日）に沿って、日本語の文書を書く・書き直す・点検する、Claude Code 用のスキルです。

**状態**: スキル本体、参照資料、点検スクリプト（`kouyoubun/scripts/kouyoubun_lint.py`、標準ライブラリだけ）とテスト（`test_kouyoubun_lint.py`）まで完成。表外音訓と、送り仮名の 186 語の検出は、未実装です（`kouyoubun/DESIGN.md` の 4）。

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
| `kouyoubun/scripts/kouyoubun_lint.py` | 機械で確かめられる規則の点検（`python3 kouyoubun_lint.py --profile standard 文書.md`） |
| `kouyoubun/scripts/test_kouyoubun_lint.py` | 点検スクリプトのテスト（`python3 -m pytest -q`） |
| `kouyoubun/scripts/joyo.txt` | 常用漢字表の字種 2,136 字 |
| `kouyoubun/DESIGN.md` | 設計と、点検スクリプトの仕様 |

## 出典・ライセンス・注意事項

- **非公式のスキルです。** 文化庁・文部科学省・文化審議会その他の国の機関が、作成・監修・推奨・公認したものではありません。
- 文化審議会「公用文作成の考え方」（建議、令和 4 年 1 月 7 日）と、その解説、訓令「公用文における漢字使用等について」（平成 22 年内閣訓令第 1 号）を、AI エージェント向けに、編集・加工して作りました（取得日 2026-12-04）。
  - 建議の紹介ページ: https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/93650001_01.html
- 公表資料に由来する部分は、「文部科学省ウェブサイト利用規約」（対象に `bunka.go.jp` を含む。公共データ利用規約（第 1.0 版）に準拠し、CC BY 4.0 と互換）に従います。制作者が独自に作った部分は、MIT License です（`LICENSE`）。
- 書き起こし・整形・整理に、誤りが入っている可能性があります。実際の公文書では、最新の原典と、各機関の規程を確かめてください。
- 詳しい出典、加工の内容、規約との照合の結果、第三者の権利、免責事項は、**`NOTICE.md`** を見てください。
