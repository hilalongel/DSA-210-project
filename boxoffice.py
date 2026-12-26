"""Read the course archive and parse weekend charts from Box Office Türkiye."""

from pathlib import Path
import re
from urllib.request import urlopen

from lxml import html
import pandas as pd

YEARS = (2022, 2023, 2024)
SEASONS = ("Winter", "Spring", "Summer", "Autumn")
# Source reference checks. Each tuple holds the release title prefix, screens and
# weekend admissions for the first film on the corresponding chart.
REFERENCE = {
    (2022, 1): ("Kesişme", 509, 190387),
    (2023, 1): ("Avatar", 1093, 189258),
    (2023, 29): ("Mission: Impossible", 683, 69702),
    (2024, 1): ("Rafadan Tayfa 4", 658, 254935),
    (2024, 2): ("Rafadan Tayfa 4", 574, 239178),
    (2024, 52): ("Moana 2", 397, 79220),
}


def season(week):
    """Use the week ranges in the original DSA 210 analysis."""
    if not 1 <= week <= 52:
        raise ValueError("Expected chart weeks 1 to 52")
    if week <= 8 or week >= 49:
        return "Winter"
    if week <= 21:
        return "Spring"
    return "Summer" if week <= 34 else "Autumn"


def load_archive(folder="."):
    """Read the three original CSVs without modifying their legacy headers."""
    parts = []
    for year in YEARS:
        path = Path(folder) / f"weekend_boxoffice_{year}.csv"
        df = pd.read_csv(path)
        if list(df.columns) != ["Year", "Week", "Movie", "Viewers"]:
            raise ValueError(f"Unexpected legacy columns in {path}")
        df = df.rename(columns={"Viewers": "Screens"})
        if df.isna().any().any() or not df.Year.eq(year).all():
            raise ValueError(f"Unexpected year or missing value in {path}")
        if df.groupby("Week").size().to_dict() != dict.fromkeys(range(1, 53), 10):
            raise ValueError(f"Expected 52 charts of ten films in {path}")
        if not pd.api.types.is_integer_dtype(df.Screens) or not df.Screens.gt(0).all():
            raise ValueError(f"Expected positive integer screen counts in {path}")
        df["Movie"] = df.Movie.str.split().str.join(" ")
        if df.Movie.eq("").any() or df.duplicated(["Week", "Movie"]).any():
            raise ValueError(f"Empty or duplicate movie in {path}")
        parts.append(df)
    archive = pd.concat(parts, ignore_index=True)
    for (year, week), (prefix, screens, _) in REFERENCE.items():
        first = archive.loc[archive.Year.eq(year) & archive.Week.eq(week)].iloc[0]
        if not first.Movie.startswith(prefix) or first.Screens != screens:
            raise ValueError(f"Source check failed for {year}-{week}. Check the field and ordering.")
    archive["Season"] = archive.Week.map(season)
    return archive


def summary(df):
    return (df.groupby("Season")["Screens"]
            .agg(listings="size", median="median", mean="mean")
            .reindex(SEASONS).round(2))


def _text(cell):
    return " ".join(" ".join(cell.itertext()).split())


def _count(text):
    if not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)", text):
        raise ValueError(f"Invalid count {text!r}")
    return int(text.replace(".", ""))


def parse_chart(document, year, week, limit=10):
    """Read exact column headings and fail if the table becomes ambiguous."""
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Expected a positive number of rows")
    if isinstance(document, bytes):
        document = document.decode("utf-8-sig")
    tables = html.fromstring(document).xpath(
        'descendant-or-self::table[contains(concat(" ", normalize-space(@class), " "), " box-office-table ")]'
    )
    required = ("Film Adı", "Salon", "Hafta Sonu Seyirci")
    matches = []
    for table in tables:
        for row in table.xpath(".//tr[th]"):
            names = [_text(c) for c in row.xpath("./th|./td")]
            if all(names.count(col) == 1 for col in required):
                matches.append((table, names))
    if len(matches) != 1:
        raise ValueError("Expected one chart with unique Film Adı, Salon and Hafta Sonu Seyirci fields")
    table, names = matches[0]
    records = []
    for tr in table.xpath(".//tr[td and not(th) and not(ancestor::tfoot)]")[:limit]:
        cells = [_text(c) for c in tr.xpath("./td")]
        if len(cells) != len(names):
            raise ValueError("Header and row widths differ")
        values = dict(zip(names, cells))
        movie = values["Film Adı"]
        if not movie:
            raise ValueError("Missing movie title")
        records.append({"Year": year, "Week": week, "Movie": movie,
                        "Screens": _count(values["Salon"]),
                        "WeekendViewers": _count(values["Hafta Sonu Seyirci"])})
    if len(records) != limit or len({r["Movie"] for r in records}) != limit:
        raise ValueError("Missing or duplicated movie rows")
    if (year, week) in REFERENCE:
        title, screens, viewers = REFERENCE[year, week]
        first = records[0]
        if (not first["Movie"].startswith(title) or first["Screens"] != screens
                or first["WeekendViewers"] != viewers):
            raise ValueError("The source differs from the reference. Review the chart.")
    return pd.DataFrame(records)


def read_weekend(year, week):
    """Fetch a single public weekend table on request. Never overwrite the archive."""
    if year not in YEARS or week not in range(1, 53):
        raise ValueError("Choose an archive year and week")
    url = f"https://boxofficeturkiye.com/hafta-sonu/detay/{year}-{week}"
    with urlopen(url, timeout=20) as response:
        return parse_chart(response.read(), year, week)


def returning_films(df):
    """Pair each listing with the same release one chart earlier in the same year."""
    previous = df[["Year", "Week", "Movie", "Screens"]].copy()
    previous["PreviousRank"] = previous.groupby(["Year", "Week"]).cumcount() + 1
    previous["Week"] += 1
    previous = previous.rename(columns={"Screens": "PreviousScreens"})
    return df.merge(previous, on=["Year", "Week", "Movie"], how="inner",
                    validate="one_to_one").sort_values(["Year", "Week"])


def compare_models(pairs):
    """Evaluate fixed alternatives on the 2024 holdout, keeping one row per listing."""
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.tree import DecisionTreeRegressor

    train = pairs.loc[pairs.Year < 2024]
    test = pairs.loc[pairs.Year == 2024]
    features = ["PreviousScreens", "PreviousRank", "Week"]
    predictions = {"Last weekend": test.PreviousScreens}
    models = {
        "Linear regression": LinearRegression(),
        "Decision tree": DecisionTreeRegressor(max_depth=4, min_samples_leaf=10, random_state=42),
        "Random forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42),
    }
    for label, model in models.items():
        model.fit(train[features], train.Screens)
        predictions[label] = model.predict(test[features]).clip(min=0)
    results = []
    for label, estimate in predictions.items():
        results.append({
            "Model": label,
            "MAE": mean_absolute_error(test.Screens, estimate),
            "RMSE": mean_squared_error(test.Screens, estimate) ** 0.5,
            "R2": r2_score(test.Screens, estimate),
        })
    return pd.DataFrame(results).set_index("Model").round({"MAE": 2, "RMSE": 2, "R2": 3})
