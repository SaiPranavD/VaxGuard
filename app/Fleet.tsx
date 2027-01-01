import Alerts from "./Alerts";
import { useEffect, useState } from "react";
import { displayName } from "./demoNames";
import { api } from "./Console";
export default function Fleet({ go }: { go: (s: string) => void }) {
  const [selected, pick] = useState(""),
    [trip, show] = useState<any>();
  const [rows, set] = useState<any[]>([]),
    [status, filter] = useState(""),
    [q, search] = useState(""),
    [err, fail] = useState(false);
  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const data = await api("transport");
        const detail = selected ? await api("journey/" + selected) : null;
        if (active) {
          set(data.Manifests);
          show(detail);
          fail(false);
        }
      } catch {
        if (active) fail(true);
      }
    }
    load();
    const timer = setInterval(load, 3000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [selected]);
  const list = rows
    .filter(
      (x) =>
        (!status || x.state === status) && x.tracking_code.includes(q.trim()),
    )
    .sort(
      (a, b) =>
        Number(a.status === "Available") - Number(b.status === "Available"),
    );
  const route = selected
    ? trip
    : list.find((x) => x.state === "Dispatched") || list[0];
  return (
    <>
      {err && <p role="alert">Refresh failed · data may be stale</p>}
      {selected && (
        <section>
          <button onClick={() => pick("")}>← All shipments</button>
          {trip?.tracking_code === selected && !err && <Details r={trip} />}
        </section>
      )}
      <section className="metrics">
        {["Planned", "Dispatched", "Received"].map((s) => (
          <div key={s}>
            {s}
            <strong>{rows.filter((r) => r.state === s).length}</strong>
          </div>
        ))}
        <div>
          Held shipments
          <strong>{rows.filter((r) => r.status !== "Available").length}</strong>
        </div>
      </section>
      <div className="tripPair">
        {route && (
          <section className="routeBoard">
            <strong>
              {route.sender} → {route.receiver} · #{route.tracking_code}
            </strong>
            <span>
              {route.vehicle} · {route.state} · Route illustration, no GPS
            </span>
          </section>
        )}
        <div>
          {!selected && route && (
            <section className="routeSummary">
              <small>
                Shipment #{route.tracking_code} · {route.state}
              </small>
              <h2>
                {route.sender} → {route.receiver}
              </h2>
              <p>
                {route.vehicle} · {route.lot} · {route.qty} doses
              </p>
              <h2>
                {route.temperature == null
                  ? "No samples"
                  : route.temperature.toFixed(1) + " °C"}{" "}
                · Range {route.low}–{route.high} °C
              </h2>
              <button onClick={() => pick(route.tracking_code)}>
                Open shipment →
              </button>
            </section>
          )}
          <Alerts go={go} code={selected || undefined} compact={!selected} />
        </div>
      </div>
      <section>
        <h2>Shipment tracking</h2>
        <select
          aria-label="Status filter"
          value={status}
          onChange={(e) => filter(e.target.value)}
        >
          <option value="">All statuses</option>
          {["Planned", "Dispatched", "Received"].map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
        <input
          aria-label="Tracking ID"
          placeholder="Search six-digit tracking ID"
          value={q}
          onChange={(e) => search(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && list.length === 1)
              pick(list[0].tracking_code);
          }}
        />
        <table>
          <thead>
            <tr>
              {[
                "Tracking ID",
                "Route",
                "Vehicle",
                "Batch",
                "Doses",
                "Last °C",
                "Status",
                "Quality",
              ].map((x) => (
                <th key={x}>{x}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {list.map((r) => (
              <tr key={r.id}>
                <td>
                  <button onClick={() => pick(r.tracking_code)}>
                    {r.tracking_code}
                  </button>
                </td>
                <td>
                  {r.sender} → {r.receiver}
                </td>
                <td>{r.vehicle}</td>
                <td>{r.lot}</td>
                <td>{r.qty}</td>
                <td>
                  {r.temperature == null ? (
                    "—"
                  ) : (
                    <>
                      <meter
                        min={r.low - 2}
                        max={r.high + 2}
                        low={r.low}
                        high={r.high}
                        optimum={(r.high + r.low) / 2}
                        value={r.temperature}
                      />{" "}
                      {r.temperature.toFixed(1)}
                    </>
                  )}
                </td>
                <td>{r.state}</td>
                <td>
                  <span className={r.status === "Available" ? "safe" : "held"}>
                    {r.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!list.length && <p>No matching shipments in your scope.</p>}
      </section>
    </>
  );
}

function Details({ r }: { r: any }) {
  const samples = r.samples,
    last = samples.at(-1),
    min = Math.min(r.low, ...samples.map((x: any) => x.temp)) - 1,
    max = Math.max(r.high, ...samples.map((x: any) => x.temp)) + 1;
  const y = (n: number) => 160 - (140 * (n - min)) / (max - min);
  const time = (t: number) => new Date(t * 1000).toLocaleString();
  return (
    <>
      <h2>
        Shipment #{r.tracking_code} · {r.sender} → {r.receiver} · {r.state}
      </h2>
      <div className="tripPair">
        <section>
          <h2>
            {r.stale
              ? "Monitoring gap"
              : last
                ? last.temp.toFixed(2) + " °C"
                : "Awaiting readings"}{" "}
            · Range {r.low}–{r.high} °C
          </h2>
          <svg viewBox="0 0 600 180" aria-label="Vehicle temperature history">
            <rect
              x="0"
              y={y(r.high)}
              width="600"
              height={y(r.low) - y(r.high)}
              fill="#e1f6e8"
            />
            {samples.map((v: any, i: number) => {
              const x = (i * 595) / Math.max(1, samples.length - 1);
              return (
                <g key={i}>
                  {i > 0 && (
                    <line
                      stroke="#2449ed"
                      strokeWidth="2"
                      x1={((i - 1) * 595) / (samples.length - 1)}
                      y1={y(samples[i - 1].temp)}
                      x2={x}
                      y2={y(v.temp)}
                    />
                  )}
                  <circle
                    cx={x + 1}
                    cy={y(v.temp)}
                    r="3"
                    fill={
                      v.temp > r.high || v.temp < r.low ? "#c12a18" : "#2449ed"
                    }
                  >
                    <title>
                      {time(v.at)} · {v.temp} °C
                    </title>
                  </circle>
                </g>
              );
            })}
          </svg>
          <p>
            {last && time(last.at)} · {r.sensor} · {last?.source}
          </p>
          AI forecast ·{" "}
          {r.forecast[0]?.seconds != null && !r.stale
            ? r.forecast[0].seconds + " s to limit"
            : "Unavailable"}
        </section>
        <section>
          <h2>
            {r.vehicle} · {r.qty} doses
          </h2>
          {["carrier", "caretaker", "supervisor"].map((k) => (
            <p key={k}>
              {k === "carrier" ? "Driver" : k} · {displayName(r[k])}
            </p>
          ))}
          <hr />
          {r.lot} · {r.product} · {r.manufacturer}
          <p>
            Expiry {r.expiry} · {r.status}
          </p>
        </section>
      </div>
      {r.events.map((e: any) => (
        <p key={e.event}>
          {time(e.at)} · {e.event} · {displayName(e.actor)}
        </p>
      ))}
      <details>
        <summary>All temperature samples ({samples.length})</summary>
        {samples.map((x: any, i: number) => (
          <p key={i}>
            {time(x.at)} · {x.temp.toFixed(2)} °C · {x.source}
          </p>
        ))}
      </details>
    </>
  );
}
