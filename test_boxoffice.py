import unittest
from boxoffice import parse_chart, season, returning_films, load_archive, summary

# Small test fixture mirroring the 2024 week 2 chart. The three counts differ.
HEADER = ["#", "Film Adı", "Dağıtımcı", "Salon", "Hafta", "Hafta Sonu Hasılat",
          "Hafta Sonu<br>Seyirci", "Toplam Hasılat", "Toplam Seyirci"]
ROW = ["1", "<a>Rafadan Tayfa 4</a> 29 Aralık 2023", "TME", "574", "2",
       "₺28.194.950", "239.178", "₺77.513.409", "682.433"]


def fixture(names=HEADER, values=ROW):
    head = "".join(f"<th>{v}</th>" for v in names)
    body = "".join(f"<td>{v}</td>" for v in values)
    return f'<table class="box-office-table"><thead><tr>{head}</tr></thead><tbody><tr>{body}</tr></tbody></table>'


class ChartTest(unittest.TestCase):
    def test_distinct_counts(self):
        row = parse_chart(fixture().encode(), 2024, 2, 1).iloc[0]
        self.assertEqual((row.Screens, row.WeekendViewers), (574, 239178))

    def test_reordered_columns(self):
        result = parse_chart(fixture(HEADER[::-1], ROW[::-1]), 2024, 2, 1)
        self.assertEqual(result.WeekendViewers.item(), 239178)

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            parse_chart(fixture([x.replace("Hafta Sonu", "Toplam") for x in HEADER]), 2024, 2, 1)

    def test_missing_rows(self):
        with self.assertRaises(ValueError):
            parse_chart(fixture(), 2024, 2)

    def test_ambiguous_header(self):
        with self.assertRaises(ValueError):
            parse_chart(fixture(HEADER + [HEADER[6]], ROW + [ROW[6]]), 2024, 2, 1)

    def test_invalid_number(self):
        with self.assertRaises(ValueError):
            parse_chart(fixture(values=ROW[:6] + ["2.39"] + ROW[7:]), 2024, 2, 1)

    def test_boundary_weeks(self):
        weeks = [1, 8, 9, 21, 22, 34, 35, 48, 49, 52]
        self.assertEqual([season(i) for i in weeks],
                         ["Winter"] * 2 + ["Spring"] * 2 + ["Summer"] * 2 + ["Autumn"] * 2 + ["Winter"] * 2)


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = load_archive()

    def test_shape(self):
        self.assertEqual(self.archive.shape, (1560, 5))
        self.assertNotIn("Viewers", self.archive.columns)

    def test_seasonal_medians(self):
        self.assertEqual(summary(self.archive)["median"].tolist(), [221, 194.5, 179, 203.5])

    def test_adjacent_weekends(self):
        pairs = returning_films(self.archive)
        self.assertEqual(pairs.groupby("Year").size().to_dict(), {2022: 306, 2023: 305, 2024: 299})
        self.assertFalse(pairs.Week.eq(1).any())
        row = pairs.loc[(pairs.Year == 2024) & (pairs.Week == 2) & (pairs.PreviousRank == 1)].iloc[0]
        self.assertEqual((row.PreviousScreens, row.Screens), (658, 574))


if __name__ == "__main__":
    unittest.main()
