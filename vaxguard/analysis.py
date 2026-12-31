import math

from .auth import rows, sql
from .incidents import alert


def forecast(samples, low, high, p):
    if len(samples) < p.forecast_samples:
        return None
    times = [r["at"] - samples[-1]["at"] for r in samples]
    if any(not 0 < b - a < p.heartbeat_s for a, b in zip(times, times[1:])):
        return None
    temps = [r["temp"] for r in samples]
    if not low <= temps[-1] <= high:
        return None
    n = len(samples)
    avg = sum(times) / n
    mean = sum(temps) / n
    slope = sum((x - avg) * (y - mean) for x, y in zip(times, temps)) / sum(
        (x - avg) ** 2 for x in times
    )
    if abs(slope) < 1e-6:
        return None
    spread = math.sqrt(
        sum((y - mean - slope * (x - avg)) ** 2 for x, y in zip(times, temps)) / n
    )
    eta = ((high if slope > 0 else low) - temps[-1]) / slope
    if not 0 <= eta <= p.horizon_s or abs(slope * times[0]) < max(
        p.min_trend_c, 3 * spread
    ):
        return None
    return dict(seconds=round(eta), rate=round(slope * 60, 3), spread=round(spread, 3))


def update(c, x, t, p):
    samples = rows(
        c,
        "SELECT at,temp FROM readings WHERE sensor=? ORDER BY at DESC,id DESC LIMIT ?",
        x["sensor"],
        p.forecast_samples,
    )
    try:
        prediction = forecast(samples[::-1], x["low"], x["high"], p)
    except Exception as error:
        prediction = None
        sql(c, "UPDATE health SET failures=failures+1,error=?", type(error).__name__)
    sql(c, "DELETE FROM predictions WHERE sensor=?", x["sensor"])
    if not x["low"] <= samples[0]["temp"] <= x["high"]:
        sql(
            c,
            "UPDATE forecast_log SET observed=? WHERE sensor=? AND observed IS NULL AND at>=?",
            t,
            x["sensor"],
            t - p.horizon_s,
        )
    if prediction:
        sql(
            c,
            "INSERT OR IGNORE INTO forecast_log VALUES(?,?,?,NULL)",
            x["sensor"],
            t,
            prediction["seconds"],
        )
        sql(
            c,
            "INSERT INTO predictions VALUES(?,?,?,?,?)",
            x["sensor"],
            t,
            *prediction.values(),
        )
        alert(c, x, "Predicted breach", t, p)
