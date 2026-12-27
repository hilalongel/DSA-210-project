# Seasonal patterns in Turkish cinema by genre

**Hilal Öngel · Sabancı University · DSA 210 · Individual project · Spring 2025**

I wanted to find out how cinema attendance in Türkiye varied by season and film genre. I collected weekend charts, matched films to genres and compared three regression models. A later check of the source revealed that the archived figures measure **how many screens showed each film**. They tell us about film distribution, but cannot tell us how many tickets people bought.

[Explore the data](scraping%26EDA.ipynb) · [Compare the models](3ModelsofMachineLearning.ipynb) · [Read the original May 2025 write-up](https://github.com/hilalongel/DSA-210-project/blob/5bbf25d84fe596d2228a0628344fe7875fe6ee89/README.md)

## My course project

1. **Collect and clean the data.** I used Python to gather the ten highest-ranked films from 156 [Box Office Türkiye](https://boxofficeturkiye.com/hafta-sonu) weekend charts across 2022–2024. The archive contains 1,560 film-weekend listings.
2. **Explore seasons and genres.** I cleaned film titles, matched them to TMDB genres and grouped the data by season. I used plots and one-way ANOVA to investigate seasonal differences. Films with multiple genres contributed a row to each genre.
3. **Compare models.** I used features including week, year, chart rank, holiday indicators and genre information. I trained a [random forest](MachineLearning.ipynb) and compared it with linear regression and a decision tree using a random 80/20 row split.

### Results reported in May 2025

| Model | MAE (screens) | RMSE (screens) | R² |
| --- | ---: | ---: | ---: |
| Random forest | 60.29 | 89.09 | 0.7107 |
| Decision tree | 65.47 | 99.88 | 0.6254 |
| Linear regression | 71.83 | 105.12 | 0.5962 |

The random forest had the lowest error on this split. Because the split was made after expanding films into genre rows, the same film and weekend could appear in both sets. These scores describe the course experiment only. They do not measure performance on future weekends.

### How to read the archived data

The original scraper stored the `Salon` column as `Viewers`. For example, the [second weekend of 2024](https://boxofficeturkiye.com/hafta-sonu/detay/2024-2) shows *Rafadan Tayfa 4: Hayrimatör* on **574 screens**, with **239,178 weekend admissions**. The archive contains 574. The original report's claims about audience size and genre popularity therefore remain unverified.

The linked course notebooks include corrected labels and cleared outputs. The three original CSVs are unchanged. For the course workflow, run the exploration notebook in Colab with a TMDB key, then use its `course_screen_counts_by_genre.csv` export in the model notebooks.

---

## Separate follow-up · December 2026

[Next-week screen counts for returning films](FOLLOW_UP.md) is a later analysis developed by OpenAI Codex. It uses the course data to answer a different question with a chronological split. The code, chart and results in that follow-up were added after the course submission.
