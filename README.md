# Türkiye’s weekend box office · 2022–2024

How widely are films screened across seasons, and how many screens will a returning film keep next weekend? This project uses **1,560 listings from 156 weekend charts** published by [Box Office Türkiye](https://boxofficeturkiye.com/hafta-sonu). The archive covers weeks 1–52 of each chart year from 2022 to 2024.

[Open the analysis](ScreenCounts.ipynb) · [Python code](boxoffice.py) · [Tests](test_boxoffice.py)

The median film listing appeared on **221 screens in winter** and **179 in summer**. Films that remain in the chart for several weekends contribute a listing each time. These figures describe the top ten and cannot be generalized to all releases.

![Median screens per listing by season. Winter 221, spring 194.5, summer 179, autumn 203.5.](screen-counts.png)

## Checking the data

The original course project labeled the source field `Salon` as `Viewers`. The three archived CSVs retain that label for reproducibility. The revised [loader](boxoffice.py) treats those values as screen counts, checks six reference rows and verifies that every chart contains ten distinct entries. The original course report remains in this repository for context. Its numerical results describe the mislabeled field and cannot establish attendance patterns.

For example, in [the second weekend chart of 2024](https://boxofficeturkiye.com/hafta-sonu/detay/2024-2), the leading film had **574 screens**, **239,178 weekend admissions** and **682,433 cumulative admissions**. The parser reads the first two measures by column name and keeps them separate. The historical CSVs contain only the first measure.

## A one-week estimate for returning films

The analysis pairs each release with its previous listing on consecutive weekends in the same chart year. It uses the previous screen count, previous chart rank and target week number. The training set contains 611 pairs from 2022–2023. The holdout contains 299 pairs from 2024.

| Estimate | MAE in screens | RMSE in screens | R² |
| --- | ---: | ---: | ---: |
| Previous weekend's count | 68.02 | 92.89 | 0.503 |
| Linear regression | 41.86 | 63.36 | 0.769 |
| Decision tree | 41.06 | 64.20 | 0.762 |
| Random forest | 40.31 | 61.35 | 0.783 |

The random forest reduced the mean absolute error by 27.71 screens relative to carrying last weekend's count forward. The evaluation assumes the film stays in the top ten. It excludes new entries, films that drop out, gaps and cross-year pairs. Exact title matching can miss a film when its spelling changes.

## Course project

This project began in DSA 210 at Sabancı University. The [current analysis](ScreenCounts.ipynb) runs from the three CSV files and keeps one row per film and weekend. The original course experiments are also available with corrected labels.

- [Data collection and genre exploration](scraping%26EDA.ipynb) separates screens and weekend admissions in newly collected charts. The optional genre analysis uses Google Colab and TMDB.
- [Random forest](MachineLearning.ipynb) and [model comparison](3ModelsofMachineLearning.ipynb) illustrate the earlier row-based split. A film can appear under multiple genres, so those experiments are separate from the 2024 evaluation reported here.

## Run locally

Use Python 3.12 from the repository root with the original three `weekend_boxoffice_YYYY.csv` files. The following commands work on macOS and Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m jupyter lab
```

Open `ScreenCounts.ipynb` and run all cells. This notebook and the tests work offline after installation. An optional call to `read_weekend(2024, 2)` retrieves a single live source table for comparison. Test fixtures exercise the parser offline. The reported models used scikit-learn 1.8.0 and pandas 2.2.3.

## Source checks

The first listing of each of these weekend charts was used as a reference for the archived unit.

[2022 W01](https://boxofficeturkiye.com/hafta-sonu/detay/2022-1) · [2023 W01](https://boxofficeturkiye.com/hafta-sonu/detay/2023-1) · [2023 W29](https://boxofficeturkiye.com/hafta-sonu/detay/2023-29) · [2024 W01](https://boxofficeturkiye.com/hafta-sonu/detay/2024-1) · [2024 W02](https://boxofficeturkiye.com/hafta-sonu/detay/2024-2) · [2024 W52](https://boxofficeturkiye.com/hafta-sonu/detay/2024-52)
