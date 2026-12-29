# India AQI Forecasting

Forecasting the daily Air Quality Index (AQI) of 53 Indian cities 1, 3 and 7 days ahead, with one shared model for all cities.

**[Try the live demo]([https://india-aqi-forecast.streamlit.app])**

On unseen data from January 2025 to November 2026, the final models cut forecast error by **25%, 18% and 20%** at 1, 3 and 7 days, compared with assuming AQI stays the same as today.

![Delhi forecasts against actual AQI](images/delhi_forecast.png)

## Results

RMSE in AQI points, averaged over the 53 cities (lower is better):

| Model | 1 day | 3 days | 7 days |
|---|---|---|---|
| Repeat today's AQI (baseline) | 28.94 | 39.38 | 44.55 |
| Ridge regression | 22.80 | 32.99 | 36.48 |
| Gradient boosting | **21.69** | 32.69 | 36.30 |
| LSTM | 22.18 | 32.66 | 35.98 |
| GRU | 21.93 | **32.38** | **35.65** |

The final models are gradient boosting for 1 day and GRU for 3 and 7 days. They were chosen by their RMSE on 2024 data, not on these test scores. The differences between the trained models are small; the gain over the baseline is much larger.

### Warning about very polluted days

Models trained to keep average error low rarely predict extremes, so a separate classifier estimates the chance of AQI going above 300.

| Days ahead | Bad days caught: baseline | Bad days caught: alert model | Alerts correct: baseline | Alerts correct: alert model |
|---|---|---|---|---|
| 1 | 62% | **76%** | 62% | **68%** |
| 3 | 52% | **69%** | 52% | **55%** |
| 7 | 47% | **73%** | **47%** | 45% |

## Data

- City-level AQI at 4 p.m. each day, from January 2019 to November 2026
- PM2.5, PM10, NO2, SO2, CO, ozone, NH3, humidity, wind speed and solar radiation, taken as the median across each city's monitoring stations
- 53 of the 327 cities in the archive, keeping those with AQI on at least 90% of days

**Source:** Central Pollution Control Board (CPCB) [AQI Repository](https://airquality.cpcb.gov.in/ccr/repository/aqi) and [Data Repository](https://airquality.cpcb.gov.in/ccr/repository/data), downloaded from the [india-cpcb-aqi](https://github.com/Vonter/india-cpcb-aqi) archive.

## Method

1. **Clean:** remove impossible sensor readings and carry the last known value forward for at most 3 days. Missing target values are never filled.
2. **Split by time:** train on 2019–2023, choose settings on 2024, test on 2025–2026.
3. **Features:** past AQI, rolling averages, pollutants, weather and time of year. All 44 use only information available by the end of the forecast day.
4. **Models:** Ridge and gradient boosting use those features. LSTM and GRU read the last 21 days as a sequence and predict the change from today's AQI. Each network is trained three times and the predictions are averaged.
5. **Evaluate:** RMSE, MAE, R², and precision and recall on days with AQI above 300.

## Where the model struggles

![Average error by pollution level](images/error_by_level.png)

- **Severe days:** forecasts are too low by about 31, 88 and 106 points at 1, 3 and 7 days.
- **Winter:** the average 7-day error is about 40 points in November, against 15 in August.
- **7-day alerts:** more than half are false alarms.
- **Timing:** forecasts are made at the end of the day, while AQI is published at 4 p.m. The last 8 hours of readings already count towards tomorrow's AQI, which helps the 1-day forecast most. Without today's pollutant and weather readings, gradient boosting beats the baseline by 8% instead of 25% at 1 day. At 3 and 7 days the gain barely changes (17% to 15%, and 19% to 18%).
- **Satna:** comparing day-to-day AQI changes across all cities showed that its sensor appears stuck at 70–71 throughout 2026. Leaving the city out changes the improvement over the baseline by less than half a percentage point.

## Future work

- **Live forecasts:** fetch new readings every day and update the demo automatically
- **Weather forecasts as inputs:** use the predicted wind and rain for the target day, not only today's weather
- **Uncertainty ranges:** give a likely range (such as 180 to 260) instead of a single number
- **Better severe-day forecasts:** add satellite data on crop burning, which could help in October and November
- **Sensor checks:** detect stuck sensors like Satna's automatically during cleaning

## Files

| Path | What it is |
|---|---|
| `aqi_forecasting.ipynb` | The full project, from download to error analysis |
| `demo/` | Streamlit app: pick a city and date to see its forecasts |

## Run it

**Notebook:** open it in [Google Colab](https://colab.research.google.com). Choose **Runtime > Run all**. The data downloads automatically, and Colab asks for Google Drive access to save the cleaned data and models. The run takes roughly 10 minutes without a GPU.

**Demo:**

```
cd demo
pip install -r requirements.txt
streamlit run app.py
```

The demo shows saved forecasts for 2025–2026, not a live feed.

## Data license and credits

This project contains information from [India CPCB Air Quality](https://github.com/Vonter/india-cpcb-aqi) by Vivek Matthew, which is made available here under the [Open Database License (ODbL) 1.0](http://opendatacommons.org/licenses/odbl/1.0/). `demo/data/demo_forecasts.csv` is derived from it and is shared under the same license.

The readings were originally published by India's Central Pollution Control Board (CPCB), and some contents are under copyright by CPCB. This is a non-commercial student project and is not affiliated with CPCB. The full dataset is not stored here; the notebook downloads it from the archive.
