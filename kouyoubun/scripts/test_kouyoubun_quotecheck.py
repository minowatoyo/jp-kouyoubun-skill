import unittest
from kouyoubun_quotecheck import check


class QuoteCheck(unittest.TestCase):
    def test_miscopied_quote_is_found(self):
        src = "契約の齟齬が\n生じた場合は、全て報告する。"
        rep = "「龟齬」（p.7）は表外漢字。「全て」は訓令の表記。"
        self.assertEqual([q for _, q in check(rep, src)], ["龟齬"])

    def test_quote_across_line_break_is_found_in_source(self):
        src = "条件とする\nことができる。"
        self.assertEqual(check("「条件とすることができる」を直す。", src), [])

    def test_ellipsis_and_arrow_are_skipped(self):
        self.assertEqual(check("「すること…→とできる」", "無関係"), [])


if __name__ == "__main__":
    unittest.main()
