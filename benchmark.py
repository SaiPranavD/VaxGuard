"""Isolated accelerated workload. No changes to local application data."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import quantiles
from tempfile import TemporaryDirectory
from time import perf_counter, time

from fastapi.testclient import TestClient

from vaxguard.__main__ import snapshot
from vaxguard.admin import bootstrap
from vaxguard.api import create_app
from vaxguard.storage import migrate
from vaxguard.telemetry import clock, generate, policy, sql


def run():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "perf.sqlite"
        migrate(path)
        app = create_app(path, demo=True)
        engine = app.state.engine
        bootstrap(engine, "bench-only-local")
        users = [TestClient(app, headers={"X-VaxGuard": "1"}) for _ in range(10)]
        for u in users:
            assert u.post(
                "/api/v1/sessions",
                json=dict(login="admin", password="bench-only-local"),
            ).is_success
        with engine.begin() as c:
            sql(c, "INSERT INTO sites VALUES ('A','Area','Central',0,0,'24h')")
            for j in range(100):
                sql(
                    c,
                    "INSERT INTO units VALUES(?,'A',?,'x','admin',50,2,8,0)",
                    str(j),
                    str(j),
                )
            sql(
                c,
                "INSERT INTO clock VALUES(1,'Normal',60,?,?,0,1)",
                int(time()),
                time(),
            )
            c.exec_driver_sql(
                """INSERT INTO readings(sensor,message,at,received,temp,power,door,battery,humidity,source)
                VALUES(?,?,?,?,5,1,0,100,50,'simulated')""",
                [
                    (str(j), "old" + str(k), int(time()) - 5 * (k + 1), int(time()))
                    for j in range(100)
                    for k in range(1000)
                ],
            )
            p = policy(c)

        def read(u):
            t = perf_counter()
            r = u.get("/api/v1/monitor")
            assert len(r.json()["units"]) == 100
            return perf_counter() - t

        def write():
            for _ in range(360):
                with engine.begin() as c:
                    generate(c, clock(c)[0], p)

        with ThreadPoolExecutor(11) as pool:
            t = perf_counter()
            job = pool.submit(write)
            latency = list(pool.map(read, users))
            job.result()
            elapsed = perf_counter() - t
        with engine.connect() as c:
            assert sql(c, "select count(*) from readings").scalar() == 136000
        snapshot(path, path.parent / "backup.sqlite")
        t = perf_counter()
        snapshot(
            path.parent / "backup.sqlite", path.parent / "restore.sqlite", restore=True
        )
        print(
            "36k seconds",
            round(elapsed, 2),
            "dashboard p95",
            round(quantiles(latency, n=20, method="inclusive")[18], 3),
            "restore seconds",
            round(perf_counter() - t, 3),
            "bytes",
            path.stat().st_size,
            flush=True,
        )
        for u in users:
            u.close()
        engine.dispose()


if __name__ == "__main__":
    for _ in range(3):
        run()
