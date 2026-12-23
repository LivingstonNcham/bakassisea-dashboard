"""Data and rules for the BakassiSea dashboard (no screen code here)."""
import numpy as np
import pandas as pd
import requests

POINTS = {
    'A': {'name': 'Point A', 'lat': 4.49, 'lon': 8.43},
    'B': {'name': 'Point B', 'lat': 4.13, 'lon': 8.48},
    'C': {'name': 'Point C', 'lat': 4.41, 'lon': 8.73},
}
TZ = 'Africa/Douala'
FIRST_HOUR, LAST_HOUR = 5, 18                   # daytime hours used for the daily label

# DRAFT thresholds for small canoes. Not official standards. To be reviewed with fishers.
WAVE_CAUTION, WAVE_AVOID = 0.75, 1.25           # metres
WIND_CAUTION, WIND_AVOID = 20.0, 30.0           # km/h
GUST_CAUTION, GUST_AVOID = 30.0, 45.0           # km/h

ORDER = {'NO DATA': 0, 'SAFE': 1, 'CAUTION': 2, 'AVOID': 3}


def rate(wave, wind, gust):
    """Worst of the three values decides the label."""
    if any(pd.isna(v) for v in (wave, wind, gust)):
        return 'NO DATA'
    if wave >= WAVE_AVOID or wind >= WIND_AVOID or gust >= GUST_AVOID:
        return 'AVOID'
    if wave >= WAVE_CAUTION or wind >= WIND_CAUTION or gust >= GUST_CAUTION:
        return 'CAUTION'
    return 'SAFE'


def fetch_point(lat, lon, days=5):
    """Hourly waves, wind and sea level for one point, in local time."""
    m = requests.get('https://marine-api.open-meteo.com/v1/marine',
                     params={'latitude': lat, 'longitude': lon, 'timezone': TZ, 'forecast_days': days,
                             'hourly': 'wave_height,wave_period,wave_direction,sea_level_height_msl'}, timeout=30)
    m.raise_for_status()
    w = requests.get('https://api.open-meteo.com/v1/forecast',
                     params={'latitude': lat, 'longitude': lon, 'timezone': TZ, 'forecast_days': days,
                             'hourly': 'wind_speed_10m,wind_gusts_10m,wind_direction_10m', 'wind_speed_unit': 'kmh'}, timeout=30)
    w.raise_for_status()
    dm = pd.DataFrame(m.json()['hourly'])
    dw = pd.DataFrame(w.json()['hourly'])
    df = dm.merge(dw, on='time')
    df['time'] = pd.to_datetime(df['time'])
    return df


def daily_summary(df):
    """One row per day: worst wave, wind and gust in the daytime hours, and the label."""
    d = df[(df['time'].dt.hour >= FIRST_HOUR) & (df['time'].dt.hour <= LAST_HOUR)].copy()
    d['date'] = d['time'].dt.date
    g = d.groupby('date').agg(wave=('wave_height', 'max'), wind=('wind_speed_10m', 'max'), gust=('wind_gusts_10m', 'max')).reset_index()
    g['status'] = [rate(a, b, c) for a, b, c in zip(g['wave'], g['wind'], g['gust'])]
    return g


def tide_extremes(df):
    """High and low water from the hourly sea level: a value higher (or lower) than both neighbours."""
    s = df[['time', 'sea_level_height_msl']].dropna().reset_index(drop=True)
    v = s['sea_level_height_msl'].values
    rows = []
    for i in range(1, len(v) - 1):
        if v[i] > v[i - 1] and v[i] >= v[i + 1]:
            rows.append((s['time'][i], 'high', float(v[i])))
        elif v[i] < v[i - 1] and v[i] <= v[i + 1]:
            rows.append((s['time'][i], 'low', float(v[i])))
    return pd.DataFrame(rows, columns=['time', 'kind', 'level'])