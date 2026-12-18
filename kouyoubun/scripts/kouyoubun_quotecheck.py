#!/usr/bin/env python3
"""引用の照合（誤字の確認の一部）。

報告書・指摘・修正一覧の中で、元の文書の語として「」で引いた所が、元の文書に、
その字面のまま有るかを確かめる。見付からない引用は、書き写しの誤りの疑いがある
（例: 元の文書の「齟齬」を、報告に「龟齬」と書いた）。
直し案として書いた語は、元の文書に無くてよい。候補を出すだけで、採否は読む人が決める。

使い方:  python3 kouyoubun_quotecheck.py 報告.md 元の文書.txt
標準ライブラリだけで動く。ネットワークは使わない。
"""
import re
import sys
import unicodedata


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"\s+", "", s)


def quotes(text):
    for no, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"「([^「」]{1,30})」", line):
            q = m.group(1)
            if "…" in q or "→" in q:
                continue
            yield no, q


def check(report, source):
    src = norm(source)
    out = []
    for no, q in quotes(report):
        n = norm(q)
        if n and n not in src:
            out.append((no, q))
    return out


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    report = open(argv[1], encoding="utf-8").read()
    source = open(argv[2], encoding="utf-8").read()
    miss = check(report, source)
    for no, q in miss:
        print(f"{no} [確認] 「{q}」 → 元の文書に、この字面が見付からない（書き写しの誤りか、直し案か）")
    print(f"合計: 見付からない引用 {len(miss)} 件")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
