# Final-Project

## Video

[Watch the 3-minute brief](https://youtu.be/tBxWcyT6jqw)

## Q&A

Questions and answers are in the [Issues tab](../../issues).

# How Far Ahead Can We See? Forecasting Hours Worked per Worker in Rich Countries

**Dashboard:** [final-project-rajshreehada.streamlit.app](https://final-project-rajshreehada.streamlit.app) · **Video :** https://youtu.be/tBxWcyT6jqw · **Course:** ECON 3916, Final Project

## Objective

I wanted to know how well we can predict average annual hours worked per worker five years ahead in 25 rich countries, and whether the forecast is good enough for a labour or fiscal policy analyst to plan pensions, taxes and working-time policy around. Keynes's 1930 prediction of a 15-hour week by 2030 (780 hours a year) is the benchmark claim. This is a prediction question, not a causal one: I do not claim that income or inequality causes hours to change.

## Methodology

- **Data.** Hours per worker, real GDP and population come from the Penn World Table 11.0 (Groningen Growth and Development Centre). The top 1% pre-tax income share comes from the World Inequality Database. I used OECD hours only as a cross-check; the two hours sources correlate at 0.97. After dropping rows with a missing feature, the sample is 1,345 country-years from 1955 to 2018.
- **Features.** For each country and year *t*: hours now, the change in hours over the last five years, log real GDP per person, its five-year growth, the top 1% share, and the country. Every feature is known in year *t*. The target is hours in year *t*+5.
- **Target.** Hours five years ahead correlate at 0.98 with hours now, so the models predict the five-year change in hours and add it to today's hours.
- **Models.** Model 1 is a panel linear regression with country fixed effects. Model 2 is gradient-boosted trees (150 trees, depth 2). I compared both with a naive forecast (hours stay where they are) and with Keynes's path from 2,091 hours in 1950 to 780 hours in 2030.
- **Split.** I split by time, not at random. The models train on start years 1955–2003 (970 rows) and are tested once on 2009–2018 (250 rows). I left the 125 rows from 2004–2008 out of both sets, so no training target falls in the test years.
- **Cross-validation.** I chose the model using four expanding windows inside the training years, each with the same five-year gap.
- **Uncertainty.** I report 95% bootstrap intervals for test error, plus a country-level bootstrap because rows from one country overlap in time. The dashboard's 90% prediction interval is the middle 90% of the errors on half of the test rows, and I checked its coverage on the other half.

## Key Findings

- **The best model beats "no change", but only slightly.** On the test years, gradient-boosted trees missed by an RMSE of 44.0 hours (95% CI 38.4 to 49.8), against 49.5 (43.0 to 55.7) for assuming no change: about 11% better. The fixed-effects regression scored 49.9 and did not beat no change.
- **The gain is not certain.** When I resample whole countries, the model's gain over no change is 5.4 hours, with a 95% interval of −1.3 to 13.4. The model wins in 93 of 100 resamples, but I cannot rule out zero gain.
- **Keynes's path is far off.** It misses by 664 hours. Average hours in 2023 were about 1,560, twice his 780, and since 1980 they have fallen only about 47 hours per decade.
- **The forecast range leans downward.** For one country, the 90% interval runs from about 100 hours below the forecast to 42 hours above it, and it held 92.8% of outcomes on test rows not used to set it. On the test years the model predicted an average change of −13 hours when the actual average was −29, partly because of the 2020 pandemic.
- **Current hours are the strongest predictor.** Shuffling current hours lowers the model's test R² by 0.246, against 0.029 for five-year GDP growth. This is predictive importance, not a causal effect.
- **Recommendation.** Plan around hours that stay flat or fall slowly, and stress-test plans against a fall of about 100 hours rather than counting on a specific decline.
- **When it would fail.** A law that shortens the working week would break the model, because nothing in past data can predict it. Shocks like 2020 and countries outside these 25 also weaken it. To catch this, I would compare each year's forecast error with the no-change error.

## Reproduce the headline number

1. Open `final_project.ipynb` in Google Colab and choose **Runtime → Run all**. It reads the data straight from this repository's `data/` folder.
2. The cell **"Numbers my report quotes"** prints the test RMSE of 44.0 for gradient-boosted trees and 49.5 for no change, with their intervals.
3. To run the dashboard locally: `pip install -r requirements.txt`, then `streamlit run app.py`. Use Python 3.12.

## Repository contents

| File | What it is |
| --- | --- |
| `final_project.ipynb` | The analysis: data, EDA, models, evaluation, and the files the app loads |
| `app.py` | The Streamlit dashboard |
| `requirements.txt` | Pinned library versions (scikit-learn 1.6.1 must match `model.pkl`) |
| `model.pkl` | The fitted gradient-boosted trees model |
| `app_numbers.json` | Column order, interval ends and error figures used by the app |
| `latest_features.csv`, `hours_history.csv` | Each country's latest data and hours history, for the app |
| `data/` | Penn World Table 11.0, World Inequality Database and OECD source files |

## Sources

- Feenstra, R. C., Inklaar, R., & Timmer, M. P. (2015). The next generation of the Penn World Table. *American Economic Review*, 105(10), 3150–3182. [Penn World Table 11.0](https://www.rug.nl/ggdc/productivity/pwt/)
- [World Inequality Database](https://wid.world/data/): pre-tax national income share, top 1%
- [OECD Data Explorer](https://data-explorer.oecd.org/): average annual hours actually worked per worker
- Keynes, J. M. (1930). Economic possibilities for our grandchildren.
