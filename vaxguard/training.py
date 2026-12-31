from .auth import audit, hasher, sql
from .telemetry import now


def seed(c):
    if not sql(c, "SELECT 1 FROM sites").scalar():
        for index, (site, kind) in enumerate(
            [
                ("East", "Hospital"),
                ("West", "Village"),
                ("Factory", "Manufacturer"),
                ("Depot", "Central"),
                ("Regional", "Regional"),
                ("District", "District"),
            ]
        ):
            sql(
                c,
                "INSERT INTO sites VALUES(?,?,?,?,?,?)",
                site,
                "District",
                kind,
                17,
                78 + index * 0.1,
                "24h",
            )
            for role in ["FM", "CO", "QC", "MT", "TO"]:
                sql(
                    c,
                    "INSERT INTO users VALUES(?,?,?,?,1)",
                    role + site,
                    hasher.hash("Training-only-01"),
                    role,
                    site,
                )
            unit = ["A", "B", "C", "D", "E", "F"][index]
            sql(
                c,
                "INSERT INTO units VALUES(?,?,?,?,?,?,?,?,?)",
                unit,
                site,
                "S" + unit,
                "disabled",
                "CO" + site,
                500,
                2,
                8,
                0,
            )
        sql(
            c,
            "INSERT INTO units VALUES('Van','East','SVan','disabled','COEast',500,2,8,1)",
        )
    if sql(c, "SELECT 1 FROM units WHERE unit='A' AND credential='disabled'").scalar():
        sql(
            c,
            "INSERT INTO lots VALUES('TRAIN-01','Practice vaccine','Training lab','2025-01-01','2099-01-01',2,8)",
        )
        i = sql(
            c,
            "INSERT INTO stock(lot,unit,qty,status,since) VALUES('TRAIN-01','A',100,'Available',?)",
            now(c),
        ).lastrowid
        sql(
            c,
            "INSERT INTO movements(slice,at,delta,actor,note) VALUES(?,?,?,?,?)",
            i,
            now(c),
            100,
            "system",
            "Training receipt",
        )
        audit(c, "system", "seed", "TRAIN-01")
