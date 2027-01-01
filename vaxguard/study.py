import io
from urllib.parse import quote

import qrcode
from fastapi import Request, Response
from qrcode.image.svg import SvgPathImage

from .auth import DB, APIRouter, U, permit, require, rows
from .inventory import inventory

router = APIRouter(prefix="/api/v1")


@router.get("/passport")
def passport(lot: str, request: Request, qr: bool = False, c=DB, u=U):
    permit(u, "SA FM CO QC")
    items = [x for x in inventory(c, u) if x["lot"] == lot]
    require(items, 404)
    if qr:
        output = io.BytesIO()
        url = f"http://127.0.0.1:{request.url.port or 80}/employee?lot=" + quote(
            lot, safe=""
        )
        qrcode.make(url, image_factory=SvgPathImage).save(output)
        return Response(
            output.getvalue(),
            media_type="image/svg+xml",
            headers={"Cache-Control": "no-store"},
        )
    ids = {x["id"] for x in items}
    history = {}
    for table in ("movements", "exposures", "decisions", "shipments"):
        history[table] = [
            x for x in rows(c, "SELECT * FROM " + table) if x["slice"] in ids
        ]
    trips = {x["id"] for x in history["shipments"]}
    history["custody"] = [
        x for x in rows(c, "SELECT * FROM custody") if x["shipment"] in trips
    ]
    return dict(Stock=items, **history)


@router.get("/comparison")
def compare(
    sensor: str, first: int, second: int, quantity: int, request: Request, c=DB, u=U
):
    permit(u, "SA")
    require(
        request.app.state.demo
        and 0 <= first < second <= 86400
        and 0 < quantity <= 1000000,
        422,
        "Choose increasing response times in seconds",
    )
    samples = rows(
        c,
        """SELECT at,temp,low,high FROM readings JOIN units USING(sensor)
          WHERE sensor=? AND source='simulated' ORDER BY at""",
        sensor,
    )
    require(len(samples) > 1, 409, "Run a training scenario first")
    first_bad = next(
        (x["at"] for x in samples if not x["low"] <= x["temp"] <= x["high"]), None
    )
    require(
        first_bad is not None and samples[-1]["at"] >= first_bad + second,
        409,
        "Need more recorded time after a breach",
    )
    result = []
    for delay in (first, second):
        elapsed = sum(
            max(0, min(b["at"], first_bad + delay) - a["at"])
            for a, b in zip(samples, samples[1:])
            if not a["low"] <= a["temp"] <= a["high"]
        )
        result.append(
            dict(
                response_s=delay,
                receipt_at=first_bad + delay,
                outside_s=elapsed,
                dose_minutes=round(elapsed * quantity / 60, 2),
            )
        )
    return result
