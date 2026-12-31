"""Reproducible illustrative forecast check on generated five-second samples."""

from random import Random
from statistics import mean, median

from vaxguard.analysis import forecast
from vaxguard.registry import Policy


def evaluate(seed=1097):
    rng = Random(seed)
    p = Policy()
    results = {k: [] for k in ("trend", "last_pair", "persistence")}
    for trial in range(120):
        slope = rng.uniform(0.02, 0.15) * (-1 if trial % 2 else 1) if trial < 80 else 0
        # Include transient warming that reverses before crossing.
        samples = [
            dict(
                at=i * 5,
                temp=5
                + slope * max(0, i - 12)
                + rng.uniform(-0.09, 0.09)
                + (max(0, 1.5 - abs(30 - i) * 0.1) if trial >= 100 else 0),
            )
            for i in range(180)
        ]
        actual = next(
            (i for i, x in enumerate(samples) if not 2 <= x["temp"] <= 8), None
        )
        estimates = {k: None for k in results}
        for i in range(5, actual or len(samples)):
            segment = samples[i - 5 : i + 1]
            pred = forecast(segment, 2, 8, p)
            diff = segment[-1]["temp"] - segment[-2]["temp"]
            eta = (
                ((8 if diff > 0 else 2) - segment[-1]["temp"]) * 5 / diff
                if diff
                else 10000
            )
            for key, value in [("trend", pred and pred["seconds"]), ("last_pair", eta)]:
                if (
                    value is not None
                    and 0 <= value <= p.horizon_s
                    and estimates[key] is None
                ):
                    estimates[key] = (i, value)
        for key, estimate in estimates.items():
            results[key].append((actual, estimate))
    for key, events in results.items():
        matches = [
            ((a - e[0]) * 5, e[1])
            for a, e in events
            if a and e and (a - e[0]) * 5 <= p.horizon_s
        ]
        alarms = sum(e is not None for _, e in events)
        print(
            key,
            "events",
            sum(bool(a) for a, e in events),
            "alarms",
            alarms,
            "matched",
            len(matches),
            "median lead",
            median(a for a, _ in matches) if matches else None,
            "MAE",
            round(mean(abs(a - b) for a, b in matches), 2) if matches else None,
        )


if __name__ == "__main__":
    evaluate()
