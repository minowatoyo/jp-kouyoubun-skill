# -*- coding: utf-8 -*-
"""kouyoubun_lint.py のテスト。

入力は、全て、このファイルの中に書いた合成の文。外のファイル・実データは読まない
（読むのは、常用漢字の一覧 joyo.txt と、CLI の試験で作る一時ファイルだけ）。
規則ごとに、「当たる例」と「当たらない例」を書く。

    cd scripts && python3 -m pytest -q test_kouyoubun_lint.py
"""
import json
import os
import re
import subprocess
import sys

import pytest

import kouyoubun_lint as L

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "kouyoubun_lint.py")


def run(text, profile="standard", **kw):
    return L.lint_text(text, profile, **kw)


def ids(text, profile="standard", **kw):
    return [f.rule for f in run(text, profile, **kw)]


def hit(text, rule, profile="standard", **kw):
    return rule in ids(text, profile, **kw)


def get(text, rule, profile="standard", **kw):
    return [f for f in run(text, profile, **kw) if f.rule == rule]


def sev(text, rule, profile="standard", **kw):
    fs = get(text, rule, profile, **kw)
    assert fs, "%s が出ていない: %r" % (rule, text)
    return fs[0].severity


# ---------------------------------------------------------------------------
# 規則の表そのもの
# ---------------------------------------------------------------------------

def test_規則の表は1規則1項目():
    all_ids = [r.id for r in L.RULES]
    assert len(all_ids) == len(set(all_ids))
    for r in L.RULES:
        assert r.sev in L.SEVERITIES
        assert len(r.prof) == 3
        assert r.ref
        assert (r.kind == "re") == (r.pattern is not None)


def test_仕様の規則IDが全てある():
    want = ("K1 K2 H1 H2 H3 H4 H5 H6 H7 H8 H9 H10 H11 H12 H13 H14 H15 H16 H17 H18 H19 H20 H21 "
            "H22 H23 H24 H25 H26 N1 N2 N3 N4 N5 N6 N7 N8 P1 P2 P3 P4 P5 P6 P7 P8 P9 G1 G2 "
            "Y1 Y2 Y3 Y4 Y5 Y6 Y7 Y8 Y9 Y10 Y11 Y12 Y13 Y14 Y15 S1 S1b S2 S3 S4 S5 S6 S7").split()
    assert sorted(want) == sorted(L.RULE_IDS)


def test_常用漢字の一覧は2136字():
    assert len(L.load_joyo()) == 2136


# ---------------------------------------------------------------------------
# K
# ---------------------------------------------------------------------------

def test_K1_当たる_直し案に改ざん():
    fs = get("改竄を防ぐ。", "K1")
    assert len(fs) == 1
    assert fs[0].text == "竄"
    assert "改ざん" in fs[0].suggestion
    assert fs[0].severity == "判断"


def test_K1_当たらない():
    assert not hit("改善を図る。", "K1")


def test_K1_同じ字は1件にまとめ_出現行を列挙():
    fs = get("改竄を防ぐ。\n\n改竄は許さない。", "K1")
    assert len(fs) == 1
    assert "1" in fs[0].suggestion and "3" in fs[0].suggestion
    assert fs[0].line == 1


def test_K1_辞書にない語は固有名詞の助言():
    fs = get("鱒を釣る。", "K1")
    assert fs and "固有名詞" in fs[0].suggestion


def test_K1_Hで拾う語は二重に出さない():
    assert not hit("殆ど終わった。", "K1")
    assert hit("殆ど終わった。", "H20")


def test_K1_踊り字と〇は対象外():
    assert not hit("人々が二〇二四年に集まる。", "K1")


def test_K1_no_kanjiで止まる():
    assert not hit("改竄を防ぐ。", "K1", kanji=False)


def test_K2_当たる_strictだけ():
    assert hit("予算を填める。", "K2", "strict")
    assert not hit("予算を填める。", "K2", "standard")
    assert not hit("予算を填める。", "K2", "plain")
    f = get("予算を填める。", "K2", "strict")[0]
    assert f.suggestion == "塡" and "表示できない" in f.note
    assert f.severity == "判断"


def test_K2_K1では出さない():
    assert not hit("予算を填める。", "K1", "strict")


def test_K2_当たらない():
    assert not hit("予算を塡める。", "K2", "strict")


# ---------------------------------------------------------------------------
# H
# ---------------------------------------------------------------------------

def test_H1():
    assert hit("提出して下さい。", "H1")
    assert hit("御確認下さい。", "H1")
    assert not hit("贈物を下さる。", "H1")
    assert not hit("提出してください。", "H1")


def test_H2():
    assert hit("御確認して頂く。", "H2")
    assert not hit("賞状を頂く。", "H2")


def test_H3():
    assert hit("見て欲しい。", "H3")
    assert not hit("資格が欲しい。", "H3")


def test_H4():
    assert hit("提出して良い。", "H4")
    assert hit("見ても良い。", "H4")
    assert not hit("声が良い。", "H4")


def test_H5():
    assert hit("調べて行く。", "H5")
    assert hit("やって来た。", "H5")
    assert not hit("街へ行く。", "H5")
    assert sev("調べて行く。", "H5") == "判断"


def test_H6():
    assert hit("利用が出来る。", "H6")
    assert not hit("出来事を記す。", "H6")
    assert not hit("出来高を数える。", "H6")
    assert not hit("出来上がりを待つ。", "H6")


def test_H7():
    assert hit("会場に居る。", "H7")
    assert hit("待って居ます。", "H7")
    assert not hit("居住地を示す。", "H7")
    assert not hit("居場所を示す。", "H7")


def test_H8():
    assert hit("委員と成る。", "H8")
    assert not hit("三者から成る。", "H8")
    assert not hit("議論が成り立つ。", "H8")


def test_H9():
    assert hit("問題が無い。", "H9")
    assert hit("方法が有る。", "H9")
    assert hit("所在が在る。", "H9")
    assert not hit("有無を確かめる。", "H9")


def test_H10():
    assert hit("従って、延期する。", "H10")
    assert hit("更に、検討する。", "H10")
    assert hit("又、報告する。", "H10")
    assert hit("確認した。但し、例外がある。", "H10")
    assert not hit("規則に従って処理する。", "H10")
    assert not hit("更に検討を進める。", "H10")
    assert not hit("甲及び乙が協議する。", "H10")
    f = get("更に、検討する。", "H10")[0]
    assert f.suggestion == "さらに" and f.text == "更に"


def test_H11():
    assert hit("この事を伝える。", "H11")
    assert not hit("事は重大である。", "H11")


def test_H12():
    assert hit("終わった時は連絡する。", "H12")
    assert not hit("時は金なり。", "H12")


def test_H13():
    assert hit("見た所で分からない。", "H13")
    assert not hit("所在を確かめる。", "H13")


def test_H14():
    assert hit("確認の為に集まる。", "H14")
    assert not hit("為替を確かめる。", "H14")


def test_H15():
    assert hit("通知の通り実施する。", "H15")
    assert hit("説明した通りである。", "H15")
    assert not hit("大通りに面する。", "H15")
    assert not hit("表通りを歩く。", "H15")
    assert not hit("あの通りを歩く。", "H15")


def test_H16():
    assert hit("できない訳ではない。", "H16")
    assert not hit("通訳を頼む。", "H16")


def test_H17():
    assert hit("次の様に進める。", "H17")
    assert hit("見える様な形にする。", "H17")
    assert not hit("同様に扱う。", "H17")


def test_H18():
    assert hit("これ程である。", "H18")
    assert not hit("程度を示す。", "H18")
    assert sev("これ程である。", "H18") == "推奨"


def test_H19():
    assert hit("実施すると共に、報告する。", "H19")
    assert not hit("彼と共に行く。", "H19")


def test_H20():
    assert hit("色々な方法がある。", "H20")
    assert hit("予め知らせる。", "H20")
    assert hit("暫く待つ。", "H20")
    assert not hit("是非参加してください。", "H20")
    assert not hit("いろいろな方法がある。", "H20")
    assert sev("思惑がある。", "H20") == "判断"
    assert sev("色々ある。", "H20") == "必須"


def test_H21():
    assert hit("遅れる虞がある。", "H21")
    assert hit("確認し且つ報告する。", "H21")
    assert hit("法令に因り決める。", "H21")
    assert not hit("その他、必要な事項を定める。", "H21")
    assert sev("遅れる虞がある。", "H21") == "必須"
    assert sev("これの他に例がある。", "H21") == "判断"


def test_H22_standardで出てplainでは出ない():
    assert hit("Ａおよび Ｂ", "H22", "standard")
    assert hit("Ａおよび Ｂ", "H22", "strict")
    assert not hit("Ａおよび Ｂ", "H22", "plain")
    assert not hit("Ａ及び Ｂ", "H22", "standard")


def test_H23():
    assert hit("すでに終わった。", "H23")
    assert hit("確認した。つねに注意する。", "H23")   # 語頭（句点の後）
    assert not hit("既に終わった。", "H23")
    assert not hit("すでに終わった。", "H23", "plain")
    assert not hit("あまり多くない。", "H23")


def test_H24_strictだけ():
    assert hit("ご確認ください。", "H24", "strict")
    assert not hit("ご確認ください。", "H24", "standard")
    assert not hit("ご覧ください。", "H24", "strict")


def test_H25():
    assert hit("可成り進んだ。", "H25")
    assert hit("矢張り同じだ。", "H25")
    assert not hit("かなり進んだ。", "H25")


# ---------------------------------------------------------------------------
# N
# ---------------------------------------------------------------------------

def test_N1():
    assert hit("3ヶ月かかる。", "N1")
    assert hit("３カ所で行う。", "N1")
    assert not hit("3か月かかる。", "N1")
    assert get("3ヶ月かかる。", "N1")[0].suggestion == "3か月"
    assert get("３カ所で行う。", "N1")[0].suggestion == "３か所"


def test_N2_standardで必須_plainで判断():
    assert hit("三か月かかる。", "N2")
    assert sev("三か月かかる。", "N2", "standard") == "必須"
    assert sev("三か月かかる。", "N2", "strict") == "必須"
    assert sev("三か月かかる。", "N2", "plain") == "判断"
    assert not hit("三箇月かかる。", "N2")
    assert get("三か月かかる。", "N2")[0].suggestion == "三箇月"


def test_N3():
    assert hit("12000円を支払う。", "N3")
    assert get("12000円を支払う。", "N3")[0].suggestion == "12,000"
    assert not hit("2024年に行う。", "N3")
    assert not hit("12,000円を支払う。", "N3")
    assert not hit("1億2644万人が住む。", "N3")
    assert not hit("〒1008959 東京都", "N3")
    assert not hit("第1234号を示す。", "N3")
    assert not hit("0.1234人を示す。", "N3")
    assert hit("２０００人が集まる。", "N3")


def test_N4():
    assert hit("5千円を支払う。", "N4")
    assert get("5千円を支払う。", "N4")[0].suggestion == "5,000"
    assert not hit("5,000円を支払う。", "N4")


def test_N5_standardは必須_plainは判断():
    assert hit("2つの方法がある。", "N5")
    assert sev("2つの方法がある。", "N5", "standard") == "必須"
    assert sev("2つの方法がある。", "N5", "plain") == "判断"
    assert not hit("一つの方法がある。", "N5")
    assert not hit("12つの方法がある。", "N5")


def test_N6_半角と全角の混在():
    fs = get("定員は10人、予備は２人。", "N6")
    assert len(fs) == 1 and fs[0].severity == "推奨"
    assert not hit("定員は10人、予備は2人。", "N6")
    assert not hit("定員は１０人、予備は２人。", "N6")


def test_N7():
    assert hit("二〇二四年四月一日に開催する。", "N7")
    assert not hit("2024年4月1日に開催する。", "N7")
    assert not hit("二〇二四年に開催する。", "N7")


# ---------------------------------------------------------------------------
# P
# ---------------------------------------------------------------------------

def test_P1():
    fs = get("まず確認し、次に報告し，最後に提出する。", "P1")
    assert len(fs) == 1 and fs[0].severity == "必須"
    assert not hit("まず確認し、次に報告し、最後に提出する。", "P1")
    assert not hit("1,000 円，Ａ,Ｂ", "P1")


def test_P2():
    assert hit("確認した．次に進む。", "P2")
    assert hit("確認した.\n次に進む。", "P2")
    assert not hit("確認した。", "P2")
    assert not hit("README.md を読む。", "P2")


def test_P3():
    assert hit("予定している（日程は未定である）。", "P3")
    assert not hit("予定している（日程は未定である。）。", "P3")
    assert not hit("国立科学博物館（上野）に行く。", "P3")
    assert not hit("予定している（日程は未定である）。", "P3", "plain")


def test_P4():
    assert sev("開催！", "P4", "strict") == "必須"
    assert sev("開催！", "P4", "standard") == "判断"
    assert not hit("開催！", "P4", "plain")
    assert not hit("開催します。", "P4", "strict")


def test_P5():
    assert hit("開催！次回は未定。", "P5", "standard")
    assert hit("開催！次回は未定。", "P5", "plain")
    assert not hit("開催！次回は未定。", "P5", "strict")
    assert not hit("開催！ 次回は未定。", "P5")
    assert not hit("開催！」と述べた。", "P5")


def test_P6():
    assert hit("『報告書』を示す。", "P6", "standard")
    assert not hit("「『報告書』を示す」と述べた。", "P6", "standard")
    assert not hit("『報告書』を示す。", "P6", "plain")


def test_P7():
    assert hit("こゝに示す。", "P7")
    assert not hit("人々が集まる。", "P7")


def test_P8():
    assert hit("ﾃｽﾄを行う。", "P8")
    assert get("ﾃｽﾄを行う。", "P8")[0].suggestion == "テスト"
    assert hit("㈱東京商事", "P8")
    assert not hit("テストを行う。", "P8")


def test_P9_1件にまとめる():
    fs = get("①を確認し、②を実施する。", "P9")
    assert len(fs) == 1 and fs[0].severity == "判断"
    assert not hit("①を確認する。", "P9", "plain")
    assert not hit("1 を確認する。", "P9")


# ---------------------------------------------------------------------------
# G
# ---------------------------------------------------------------------------

def test_G1():
    assert hit("コンピュータを使う。", "G1")
    assert hit("ユーザが操作する。", "G1")
    assert not hit("コンピューターを使う。", "G1")
    assert not hit("モニタリングを続ける。", "G1")
    assert not hit("ユーザビリティを高める。", "G1")
    assert get("コンピュータを使う。", "G1")[0].suggestion == "コンピューター"


def test_G2():
    assert hit("ヴァイオリンを弾く。", "G2")
    assert not hit("バイオリンを弾く。", "G2")


# ---------------------------------------------------------------------------
# Y
# ---------------------------------------------------------------------------

def test_Y1():
    assert hit("4月1日より開始する。", "Y1")
    assert hit("部長より説明がある。", "Y1")
    assert not hit("東京より京都の方が寒い。", "Y1")
    assert get("4月1日より開始する。", "Y1")[0].severity == "推奨"


def test_Y2():
    assert hit("幾つか指摘する。", "Y2")
    assert hit("早めに提出する。", "Y2")
    assert not hit("3 点指摘する。", "Y2")


def test_Y3():
    assert hit("会議や研修などを行い、資料等を配る。", "Y3")
    assert hit("会議などなどを行う。", "Y3")
    assert not hit("会議などを行う。", "Y3")
    assert not hit("平等に扱う。", "Y3")


def test_Y4():
    assert hit("各都道府県ごとに集計する。", "Y4")
    assert hit("約20名くらいが参加する。", "Y4")
    assert hit("第1日目に行う。", "Y4")
    assert hit("違和感を感じる。", "Y4")
    assert hit("諸先生方に伝える。", "Y4")
    assert not hit("都道府県ごとに集計する。", "Y4")
    assert not hit("約20名が参加する。", "Y4")
    assert not hit("約束をするほどのことではない。", "Y4")
    assert "各都道府県で、都道府県ごとに" in get("各都道府県ごとに集計する。", "Y4")[0].suggestion


def test_Y5():
    assert hit("従来から行っている。", "Y5")
    assert hit("まず最初に確認する。", "Y5")
    assert sev("従来から行っている。", "Y5") == "判断"
    assert not hit("従来の方法を使う。", "Y5")


def test_Y6():
    assert hit("利用することができる。", "Y6")
    assert not hit("利用できる。", "Y6")


def test_Y7():
    assert hit("調査を実施した。", "Y7")
    assert not hit("調査した。", "Y7")
    assert not hit("実施計画を示す。", "Y7")


def test_Y8():
    assert hit("反対しないわけではない。", "Y8")
    assert not hit("反対しない。", "Y8")


def test_Y9_strictでは出ない():
    assert hit("お待ちしております。ご案内でございます。", "Y9", "standard")
    assert hit("ご案内でございます。", "Y9", "plain")
    assert not hit("ご案内でございます。", "Y9", "strict")
    assert not hit("ご案内です。", "Y9", "standard")


def test_Y10():
    assert hit("私が申します。", "Y10", "standard")
    assert not hit("私が申します。", "Y10", "strict")
    assert not hit("私が話します。", "Y10", "standard")


def test_Y11():
    assert hit("検討するべきである。", "Y11")
    assert hit("実現すべく努める。", "Y11")
    assert hit("対応すべき。", "Y11")
    assert hit("努めるべし。", "Y11")
    assert not hit("なるべく早く返す。", "Y11")
    assert not hit("検討すべきである。", "Y11")
    assert sev("対応すべき。", "Y11") == "必須"


def test_Y12():
    assert hit("以下のごとく定める。", "Y12")
    assert hit("進まんとする。", "Y12")
    assert hit("大いなる進歩を遂げた。", "Y12")
    assert not hit("以下のように定める。", "Y12")


def test_Y13_型で区分が変わる():
    t = "喫緊の課題に対応する。"
    assert not hit(t, "Y13", "strict")
    assert sev(t, "Y13", "standard") == "判断"
    assert sev(t, "Y13", "plain") == "推奨"
    assert not hit("緊急の課題に対応する。", "Y13", "plain")
    assert not hit("全てが消滅する。", "Y13", "plain")


def test_Y14():
    assert hit("女医に相談する。", "Y14")
    assert not hit("医師に相談する。", "Y14")


# ---------------------------------------------------------------------------
# S
# ---------------------------------------------------------------------------

def test_S1_61字以上():
    s61 = "あ" * 60 + "い。"   # 本文 61 字
    s60 = "あ" * 60 + "。"     # 本文 60 字
    assert hit(s61, "S1")
    assert not hit(s60, "S1")
    assert not hit("# " + "あ" * 80, "S1")
    assert not hit("- " + "あ" * 80, "S1")
    assert not hit("| " + "あ" * 80 + " |", "S1")


def test_S1_max_sentenceで変わる():
    t = "あ" * 30 + "。"
    assert not hit(t, "S1")
    assert hit(t, "S1", max_sentence=20)


def test_S1b_100字超で推奨が残る():
    t = "あ" * 101 + "。"
    assert hit(t, "S1b")
    assert not hit(t, "S1")  # 同じ位置では、区分の重い方（推奨）を残す
    assert get(t, "S1b")[0].severity == "推奨"


def test_S1_括弧内の句点で切らない():
    t = "あ" * 30 + "（" + "い" * 20 + "。" + "う" * 20 + "）。"
    assert hit(t, "S1")


def test_S2():
    assert hit("確認したが、問題はなかったが、報告する。", "S2")
    assert not hit("確認したが、報告する。", "S2")


def test_S3():
    assert hit("会議の資料の作成の担当を決める。", "S3")
    assert not hit("会議の資料を作る担当を決める。", "S3")


def test_S4_敬体の文を挙げる():
    t = "報告する。確認しました。検討する。"
    fs = get(t, "S4")
    assert len(fs) == 1
    assert fs[0].text.startswith("確認しました")
    assert fs[0].severity == "必須"
    assert fs[0].col == 6


def test_S4_当たらない():
    assert not hit("報告します。確認しました。検討します。", "S4")
    assert not hit("報告する。「決めます。」と述べた。検討する。", "S4")
    assert not hit("報告する。\n- 確認しました。\n検討する。", "S4")
    assert not hit("報告する。\n確認の結果\n検討する。", "S4")


def test_S5():
    t = "報告する。確認した。検討は必要だ。"
    assert hit(t, "S5", "standard")
    assert not hit(t, "S5", "plain")
    assert not hit("報告します。確認しました。検討は必要だ。", "S5")
    assert not hit("報告する。確認した。検討は必要である。", "S5")


def test_S6():
    assert sev("# 会議について\n", "S6", "standard") == "判断"
    assert sev("# 会議について\n", "S6", "plain") == "推奨"
    assert hit("会議について\n\n本文である。", "S6")
    assert not hit("# 会議の開催について（通知）\n", "S6")
    assert not hit("# 会議の開催通知\n", "S6")


def test_S7():
    assert hit("会議では、予算、人事、組織、広報、研修を議論する。", "S7")
    assert not hit("会議では、予算と人事を議論する。", "S7")


# ---------------------------------------------------------------------------
# 前処理・位置・出力
# ---------------------------------------------------------------------------

def test_前処理_コードブロックは対象外():
    t = "本文である。\n```\n出来る 3ヶ月\n```\n以上である。\n"
    assert not hit(t, "H6")
    assert not hit(t, "N1")
    t2 = "~~~python\n出来る 3ヶ月\n~~~\n"
    assert not hit(t2, "H6")


def test_前処理_引用行は対象外():
    assert not hit("> 利用が出来る。3ヶ月\n", "H6")
    assert not hit("> 利用が出来る。3ヶ月\n", "N1")
    assert hit("> 引用\n利用が出来る。\n", "H6")


def test_前処理_インラインコード_URL_HTMLコメント():
    assert not hit("`出来る` を示す。", "H6")
    assert not hit("参照: https://example.com/a/3ヶ月/b を見る。", "N1")
    assert not hit("連絡先は a.b@example.com である。", "P2")
    assert not hit("<!-- 3ヶ月 -->\n本文である。", "N1")
    assert not hit("<!--\n3ヶ月\n-->\n本文である。", "N1")
    assert not hit("[手引](https://example.com/3ヶ月)を見る。", "N1")
    assert hit("[3ヶ月の手引](https://example.com/a)を見る。", "N1")


def test_前処理_表の区切り行():
    t = "| 項目 | 内容 |\n|---|---|\n| 期間 | 3ヶ月 |\n"
    fs = get(t, "N1")
    assert len(fs) == 1 and fs[0].line == 3


def test_前処理は長さを変えない():
    t = "a `b` https://x.example/ <!-- c -->\n```\nd\n```\n> e\n"
    assert len(L.preprocess(t)) == len(t)
    assert [i for i, c in enumerate(L.preprocess(t)) if c == "\n"] == \
           [i for i, c in enumerate(t) if c == "\n"]


def test_行番号と桁は元の位置():
    t = "```\nコード\n```\n\n見出し\n報告である。利用が出来る。\n"
    f = get(t, "H6")[0]
    assert f.line == 6 and f.col == 10
    assert t.split("\n")[f.line - 1][f.col - 1:f.col + 1] == "出来"


def test_コードの置換後も桁がずれない():
    t = "`code` と `x` のあと、利用が出来る。"
    f = get(t, "H6")[0]
    assert f.line == 1
    assert t[f.col - 1:f.col + 1] == "出来"


def test_入力を書き換えない():
    t = "利用が出来る。\r\n3ヶ月\r\n"
    before = t
    run(t)
    assert t == before


def test_見出し_箇条書_表は文の規則の対象外_表記は対象():
    t = "# 見出し\n- 利用が出来る。確認しました。\n| 出来る |\n"
    assert not hit(t, "S4")
    assert len([f for f in run(t) if f.rule == "H6"]) == 2


def test_出力_JSONとして読める():
    t = "# 報告について\n\n提出して下さい。3ヶ月かかる。\n"
    p = subprocess.run([sys.executable, SCRIPT, "--format", "json", "-"], input=t,
                       capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0
    d = json.loads(p.stdout)
    assert d["profile"] == "standard"
    assert set(d["summary"]) == {"必須", "推奨", "判断"}
    assert sum(d["summary"].values()) == len(d["findings"])
    for f in d["findings"]:
        assert set(f) == {"line", "col", "rule", "severity", "text", "suggestion", "ref"}
    h1 = [f for f in d["findings"] if f["rule"] == "H1"][0]
    assert (h1["line"], h1["col"]) == (3, 4)
    assert t.split("\n")[2][h1["col"] - 1:h1["col"] + 3] == "て下さい"


def test_出力_textの形式():
    t = "3ヶ月かかる。\n"
    p = subprocess.run([sys.executable, SCRIPT, "-"], input=t, capture_output=True,
                       text=True, encoding="utf-8")
    lines = p.stdout.strip().split("\n")
    assert lines[0] == "1:1 [必須] N1 「3ヶ月」 → 「3か月」 （Ⅰ-4-ケ）"
    assert re.match(r"合計: 必須 \d+ 件・推奨 \d+ 件・判断 \d+ 件", lines[-1])


def test_出力は行番号順():
    fs = run("利用が出来る。\n3ヶ月かかる。\nコンピュータを使う。\n")
    keys = [(f.line, f.col) for f in fs]
    assert keys == sorted(keys)


def test_CLI_ファイル指定_終了コード(tmp_path):
    p = tmp_path / "a.md"
    p.write_text("利用が出来る。\n", encoding="utf-8")
    r = subprocess.run([sys.executable, SCRIPT, "--profile", "plain", str(p)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and "H6" in r.stdout
    assert p.read_text(encoding="utf-8") == "利用が出来る。\n"  # 書き換えない
    r = subprocess.run([sys.executable, SCRIPT, str(tmp_path / "なし.md")],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2
    q = tmp_path / "b.bin"
    q.write_bytes(b"\xff\xfe\x00bad")
    r = subprocess.run([sys.executable, SCRIPT, str(q)], capture_output=True, text=True)
    assert r.returncode == 2


def test_CLI_指摘があっても終了コードは0():
    r = subprocess.run([sys.executable, SCRIPT, "-"], input="3ヶ月。\n", capture_output=True,
                       text=True, encoding="utf-8")
    assert r.returncode == 0


def test_CLI_no_kanjiとmax_sentence():
    t = "改竄を防ぐ。" + "あ" * 30 + "。\n"
    r = subprocess.run([sys.executable, SCRIPT, "--no-kanji", "--max-sentence", "20", "-"],
                       input=t, capture_output=True, text=True, encoding="utf-8")
    assert "K1" not in r.stdout and "S1" in r.stdout


def test_同じ位置では区分の重い方を残す():
    # S1b（推奨）と S1（判断）は、同じ文頭。重い方だけ残る。
    t = "あ" * 101 + "。"
    assert [f.rule for f in run(t) if f.rule in ("S1", "S1b")] == ["S1b"]


def test_区分の件数():
    fs = run("3ヶ月かかる。")
    s = L.summarize(fs)
    assert s["必須"] >= 1 and set(s) == {"必須", "推奨", "判断"}


# --- 点検（Opus）で見付けた誤検出の回帰テスト -----------------------------------

def test_h20_shinchoku_is_not_flagged():
    """「進捗」の「捗」は常用漢字。H20（捗る→はかどる）に当たってはいけない。"""
    assert not hit("作業の進捗は順調です。", "H20")


def test_h20_hakadoru_verb_is_flagged():
    hits = get("作業が捗る。", "H20")
    assert hits and hits[0].suggestion.startswith("はかど")


def test_h20_ouka_is_not_flagged():
    assert not hit("自由を謳歌する。", "H20")


def test_h20_verb_forms_of_hyogai_kanji_are_flagged():
    for s in ("夢が叶う。", "肩を叩く。", "目的を謳う。"):
        assert hit(s, "H20"), s


# --- 自治体文書の試験で見つけた誤検出の回帰試験 -------------------------------

def test_k1_skips_foreign_line():
    t = "这是一个关于福冈县的多语言说明页面，请参考日语页面。\n"
    assert not hit(t, "K1", "plain")


def test_p1_skips_foreign_line():
    t = "这是一个说明页面，请参考日语页面，谢谢。\n参照、お願いします。\n"
    assert not hit(t, "P1", "standard")


def test_s4_ignores_question_lines():
    t = "Ｑ１ 手続きについて知りたい。\n手続きは、窓口で行います。申請書を提出してください。\n"
    assert not hit(t, "S4", "plain")


def test_s4_kudasai_kanji_is_keitai():
    t = "手続きについて教えて下さい。\n窓口で受け付けます。\n"
    assert not hit(t, "S4", "plain")


def test_s3_ignores_non_particle_no():
    assert not hit("その内容の正確性を保証するものではありません。", "S3", "plain")
    assert not hit("介護保険のサービスはどのようなものですか。", "S3", "plain")


def test_s3_still_hits_particles():
    assert hit("本年の当課の取組の中心は、文化の振興である。", "S3", "plain")
    assert hit("子どもの医療の費用の助成を行います。", "S3", "plain")


def test_s4_ignores_wish_questions():
    t = "国民年金の納付状況を知りたい。\n窓口で確認できます。年金事務所でも確認できます。\n"
    assert not hit(t, "S4", "plain")


def test_s4_still_hits_real_mix():
    t = "窓口で確認できます。年金事務所でも確認できます。\n手続は不要である。\n"
    assert hit(t, "S4", "plain")


def test_s4_ignores_ka_questions():
    t = "感染した場合はどうすればいいか。\n保健所に相談してください。療養期間は５日です。\n"
    assert not hit(t, "S4", "plain")
    # 「ですか」「ますか」は、敬体のまま数える
    t2 = "申請はできますか。\n申請は不要である。手続は窓口で行う。\n"
    assert hit(t2, "S4", "plain")


# --- 50 点の実文書の添削で見つけた点の回帰試験 ---------------------------------

def test_maru_bullet_not_counted_for_s4():
    t = "審査の結果を公表します。次のとおりです。\n○Ａ大学は、審査を継続する。\n○Ｂ大学は、採否を決定する。\n"
    assert not hit(t, "S4", "standard")


def test_n8_latin_width_mix():
    assert hit("ＰＤＦ形式とPDF形式があります。\n", "N8", "plain")
    assert not hit("PDF形式とWord形式があります。\n", "N8", "plain")
    assert get("ＰＤＦ形式とPDF形式があります。\n", "N8", "plain")[0].severity == "推奨"


def test_n6_is_recommended():
    assert get("令和８年4月10日まで。\n", "N6", "plain")[0].severity == "推奨"


def test_h26_toiawase():
    assert hit("お問い合せください。\n", "H26", "plain")
    assert hit("お問合わせはこちら。\n", "H26", "plain")
    assert not hit("お問い合わせください。\n", "H26", "plain")
    assert not hit("問合せ先\n", "H26", "strict")


def test_y6_kanou():
    f = get("選択することが可能です。\n", "Y6", "plain")
    assert f and "できる" in f[0].suggestion


def test_y15_saseteitadaku():
    assert hit("使わせていただきます。\n", "Y15", "plain")
    assert not hit("使わせていただきます。\n", "Y15", "strict")


def test_s4_ignores_exclamations():
    t = "体操の動画を公開しています。ぜひ御覧ください。\n一緒に踊って、県を盛り上げよう！\n"
    assert not hit(t, "S4", "plain")


# ---- 第 1 回の実文書試験（160 点）で見つかった誤検出の回帰試験
def test_p2_item_marker_not_flagged():
    assert not hit("ア．概要を示します。", "P2")
    assert not hit("・イ.説明します。", "P2")
    assert hit("これは誤りです．次へ進みます。", "P2")


def test_n4_unit_hyakuman_not_flagged():
    assert not hit("輸送量は12,345百万トンキロです。", "N4")
    assert not hit("予算は5百万円です。", "N4")
    assert hit("料金は3百円です。", "N4")
    assert hit("会費は2千円です。", "N4")
