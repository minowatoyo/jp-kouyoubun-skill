# kouyoubun-skill

文部科学省文化審議会建議「公用文作成の考え方」（令和 4 年 1 月 7 日）に沿って、日本語の文書を書く・書き直す・点検する・添削するスキルです。Claude Code・Gemini Antigravity・OpenAI Codex などの AI エージェントで使えます。

- **自治体職員（公務員）向け「源内」利用マニュアル**:
  - **源内工房・エージェントチャット（源内 OSS Ver.2.0 相当）で本スキルを使う場合**: **[自治体職員・情報政策課向け運用マニュアル（MANUAL-MUNICIPAL-GENNAI-V2.md）](./MANUAL-MUNICIPAL-GENNAI-V2.md)** を見てください。
  - **LGWAN 対応の生成 AI サービス（LGWAN-ASP のチャット・AI エージェント等）で使う場合**: **[自治体職員・情報政策課向け運用マニュアル（MANUAL-MUNICIPAL-LGWAN.md）](./MANUAL-MUNICIPAL-LGWAN.md)** を見てください。スキルフォルダや Python を使えないサービスでは、単一プロンプト版（下の項目）を、サービスのカスタム指示等に登録して使います。登録の方法、受入れテスト、入力してよい情報の区分を載せています。
  - **ツールを入れず、現行の源内 Web チャットや ChatGPT・Gemini・Claude のウェブ画面に貼り付けて使いたい場合**: 別リポジトリの**単一プロンプト版**（及び現行源内 Web 向け職員マニュアル） **https://github.com/minowatoyo/jp-kouyoubun-prompt** を見てください。
  - **単一プロンプト版との性能の違い**: 新規作成や分かりやすい書き直し（構成整理・住民向けの平易化）と「直しすぎない」抑制は単一プロンプト版でもほぼ同様に働きます。一方、**常用漢字 2,136 字と送り仮名 186 語の全数照合、文書全体の回数カウント（敬語 3 回以上・文体や字幅の多数派）、長文での置換漏れ防止（`--fix`）、原典全文（約 240KB）の段階参照、添削の再現性**は、Python 点検スクリプトを併用するこのスキル版が明確に優位です。短い案内文の下書き・点検には単一プロンプト版、通知・要綱・長い報告書の厳密な校正にはスキル版が向きます。

**状態**: スキル本体、参照資料、点検スクリプト（`kouyoubun/scripts/kouyoubun_lint.py`、標準ライブラリだけ）とテスト（`test_kouyoubun_lint.py`）まで完成。送り仮名の 186 語（O1）、「若しくは」の段階（H27）、表外音訓の一部（K3）、敬語の回数（`--stats`）にも対応しました。評価の記録と道具は、このリポジトリには入れていません。

## 使い方

### 1. 入れる（どれか 1 つ）

| 方法 | 手順 |
|---|---|
| Claude Code | `kouyoubun/` を、プロジェクトの `.claude/skills/`（全体なら `~/.claude/skills/`）に置く（`.../skills/kouyoubun/SKILL.md` になる） |
| Gemini Antigravity | `kouyoubun/` を、プロジェクトの `.agents/skills/`（全体なら `~/.gemini/config/skills/` 又は `~/.agents/skills/`）に置く |
| OpenAI Codex | `kouyoubun/` を、プロジェクトの `.codex/skills/`（全体なら `~/.codex/skills/`）に置く |
| Skills CLI（一括） | `npx skills add minowatoyo/jp-kouyoubun-skill -g` を実行する |
| スキルを使わず、点検だけ | `kouyoubun/scripts/kouyoubun_lint.py` だけを取り出して実行する（Python 3、標準ライブラリのみ。`joyo.txt` を同じ場所に置く。Windows では `python3` の代わりに `python`） |

### 2. 頼み方

文書の種類（告示・通知等／記録・公開資料等／解説・広報等）か、型（原則型・標準型・読みやすさ型）を言うと、確実です。言わないときは、建議の「公用文の分類例」に当てはめて、文書の種類から選びます。

| やりたいこと | 頼み方の例 |
|---|---|
| 書く | 「公用文で、説明会の開催案内を書いて。読み手は住民。」 |
| 直す | 「この文章を、公用文の書き方に直して（読みやすさ型で）。」 |
| 点検する | 「この通知案を、原則型で点検して。直さず、指摘だけ。」 |

文書の種類と型: 告示・通知等（告示・通知・規程・要綱）→ 原則型 ／ 記録・公開資料等（議事録・報道発表・統計・白書・報告書）→ 標準型 ／ 解説・広報等（住民向けの案内・Ｑ＆Ａ・広報）→ 読みやすさ型。

### 3. 点検スクリプトを、直接使う

```
python3 kouyoubun/scripts/kouyoubun_lint.py --profile standard 文書.md
python3 kouyoubun/scripts/kouyoubun_lint.py --profile plain --format json 文書.md
cat 文書.md | python3 kouyoubun/scripts/kouyoubun_lint.py --profile strict -
python3 kouyoubun/scripts/kouyoubun_lint.py --profile standard --fix 出力.md --fix-log 記録.json 文書.md
```

- `--profile`: `strict`（原則型）／`standard`（標準型）／`plain`（読みやすさ型）。
- `--format`: `text`（既定）／`json`。`--no-kanji`: 表外漢字の点検を省く。`--max-sentence N`: 長い文の目安の字数。
- `--fix OUT`: 置換が一意に決まる直し（`下さい→ください`、`3ヶ月→3か月` など。一覧は `kouyoubun/DESIGN.md` の 2.6）と、混在の統一（多い方へ）だけを当てた全文を、OUT に書く。入力は書き換えない。何度かけても、結果は同じ。`--fix-log LOG` で、当てた変更を JSON で記録する。標準出力は、直した後に残った指摘。改行（CRLF・LF）は、行ごとに保つ。「 」『 』の中は触らない。数字・英字の字幅は、全角→半角の向きだけで、全角 1 桁・半角 2 桁以上の使い分けや、全角の大文字の略語は、混在としない。`--changes 元 後 [--fix-log LOG]` は、2 つの文書の差分を、行ごとの変更の記録（JSON）にする。`--stats` は、敬語（いたします・おります・ございます・（さ）せていただく）の回数を、文書全体で数えて出す（3 回以上が多用）。`--kind speech` は、発言の記録（会見録など）として、用語・敬語・文体・文の長さの指摘を、判断にする（既定は、標題の語などで自動）。

出力の例（`行:桁 [区分] 規則 「該当」 → 直し方 （建議の項番）`）:

```
3:46 [必須] H1 「て下さい」 → 「てください」 （Ⅰ-1(3)ア）
4:4  [必須] N3 「12000」 → 「12,000」 （Ⅰ-4-イ）
4:13 [必須] S4 「なお、３ヶ月ごとに…」 → どちらかに統一（敬体 3 文・常体 1 文） （Ⅲ-1-イ）
合計: 必須 4 件・推奨 0 件・判断 2 件
```

### 4. 注意（限界）

- 出力は、**候補**です。最終の判断は、文脈を見て、人（又はモデル）が行います。
- 区分は、必須（原則に反する）・推奨・判断（文脈による）の 3 つです。
- 外国語の行（仮名のない長い行）は、和文の規則の対象外です。Ｑ＆Ａの質問文は、文体の混在に数えません。
- 表外音訓は、辞書の語（K3）だけ。「186 語の送り仮名」は、省かない形を辞書にした 105 語（O1）だけで、動詞と紛れる語は、名詞と確かめられたときだけ挙げます。
- 自治体の広報・Ｑ＆Ａのページには、`--profile plain` が向きます（試験の結果は `kouyoubun/DESIGN.md` の末尾）。

## 対象外（法令・条例）

法令（法律・政令・省令・規則）と条例は、このスキルでは**直しません**。条文は、引用として、そのまま扱います。

- 建議は、公用文の表記を法令に合わせるのを原則としています（基本的な考え方 1（2）ア）。法令は、他の文書が従う側の基準です。
- 法令の書き方（法制執務）は、建議の範囲外です。条例は、建議に出てきません。このスキルは、建議にない規則を持ちません。
- 条例の案は、各自治体の法制担当と、例規の作成要領で確かめてください。

## 中身

| ファイル | 内容 |
|---|---|
| `kouyoubun/SKILL.md` | 手順、文書の種類と三つの型（原則型・標準型・読みやすさ型）、直しすぎない、誤字の確認、出力の形 |
| `kouyoubun/agents/openai.yaml` | OpenAI Codex 用の表示名・説明の設定 |
| `kouyoubun/references/kaku-tenken.md` | 書くときの基準と、点検の進め方。書く・書き直す・点検するときに全部を読む |
| `kouyoubun/references/hyoki.md` | 表記の規則（漢字・仮名、送り仮名、外来語、数字、符号） |
| `kouyoubun/references/yougo.md` | 用語の規則（法令用語、専門用語、外来語、曖昧さ、冗長さ、敬語、配慮） |
| `kouyoubun/references/bun-kousei.md` | 考え方、文体、標題・見出し、文の書き方、構成 |
| `kouyoubun/references/kengi.md` | 建議の全文（PDF のテキスト層と照合した書き起こし） |
| `kouyoubun/references/tenken-D.md` | 手順 D（添削）の細則。添削のときは、最初に全部を読む |
| `kouyoubun/references/kaisetsu.md` | 解説の全文（機械整形。表の列と縦書きの図に崩れあり） |
| `kouyoubun/references/kunrei.md` | 訓令「公用文における漢字使用等について」の本文 |
| `kouyoubun/scripts/kouyoubun_lint.py` | 機械で確かめられる規則の点検（`python3 kouyoubun_lint.py --profile standard 文書.md`） |
| `kouyoubun/scripts/kouyoubun_quotecheck.py` | 誤字の確認の一部。報告に引いた語が、元の文書の字面と合っているかの照合（`python3 kouyoubun_quotecheck.py 報告.md 元の文書.txt`） |
| `kouyoubun/scripts/test_kouyoubun_lint.py`、`test_kouyoubun_quotecheck.py` | 二つのスクリプトのテスト（`python3 -m pytest -q`） |
| `kouyoubun/scripts/joyo.txt` | 常用漢字表の字種 2,136 字 |
| `kouyoubun/DESIGN.md` | 設計と、点検スクリプトの仕様 |

## 出典・ライセンス・注意事項

- **非公式のスキルです。** 文化庁・文部科学省・文化審議会その他の国の機関が、作成・監修・推奨・公認したものではありません。あくまで文部科学省の文書をもとに、個人（箕輪允智　博士（法学）東洋大学教授）が作成したスキルです。
- 文部科学省文化審議会「公用文作成の考え方」（建議、令和 4 年 1 月 7 日）と、その解説、訓令「公用文における漢字使用等について」（平成 22 年内閣訓令第 1 号）を、AI エージェント向けに、編集・加工して作りました（取得日 2026-12-04）。
  - 建議の紹介ページ: https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/93650001_01.html
- 公表資料に由来する部分は、「文部科学省ウェブサイト利用規約」（対象に `bunka.go.jp` を含む。公共データ利用規約（第 1.0 版）に準拠し、CC BY 4.0 と互換）に従います。制作者が独自に作った部分は、MIT License です（`LICENSE`）。
- 文書の種類ごとにテストをしたうえで公開していますが、書き起こし・整形・整理に、誤りのある可能性があります。実際の公文書では、最新の原典と、各機関の規程を確かめてください。なお、気が付いたことがあれば、GitHub の Issues（課題）でお知らせください。
- 詳しい出典、加工の内容、規約との照合の結果、第三者の権利、免責事項は、**`NOTICE.md`** を見てください。
