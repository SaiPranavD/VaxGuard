import { displayName } from "./demoNames";
import { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  CartesianGrid,
  ReferenceLine,
  Tooltip,
  XAxis,
  YAxis,
  ResponsiveContainer,
} from "recharts";
import { api } from "./Console";

const date = (s: number) => new Date(s * 1000).toLocaleString();
export default function Monitor() {
  const [snap, set] = useState<any>(),
    [connected, online] = useState(false),
    [query, search] = useState(""),
    [status, filter] = useState("All"),
    [selected, choose] = useState(""),
    [minutes, range] = useState(60);
  useEffect(() => {
    let stop = false,
      ws: WebSocket,
      timer: number,
      pending = false;
    async function refresh() {
      if (pending || stop) return;
      pending = true;
      try {
        const result = await api(
          "monitor?selected=" + encodeURIComponent(selected),
        );
        if (!stop) {
          set(result);
          online(ws?.readyState === 1);
        }
      } catch {
        online(false);
      } finally {
        pending = false;
      }
    }
    function connect() {
      ws = new WebSocket("ws://" + location.host + "/api/v1/events");
      ws.onmessage = () => refresh();
      ws.onclose = () => {
        online(false);
        if (!stop) timer = window.setTimeout(connect, 2000);
      };
    }
    connect();
    refresh();
    const poll = setInterval(refresh, 5000);
    return () => {
      stop = true;
      clearTimeout(timer);
      clearInterval(poll);
      ws.close();
    };
  }, [selected]);
  useEffect(() => {
    if (snap && selected && !snap.units.some((r: any) => r.unit === selected))
      choose("");
  }, [snap, selected]);
  if (!snap) return <p>Waiting for monitoring data…</p>;
  const units = snap.units.filter(
    (x: any) =>
      [x.site, x.region, x.unit]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()) &&
      (status === "All" || x.status === status),
  );
  const x = units.find((r: any) => r.unit === selected) || units[0];
  const history = x?.history.filter((r: any) => r.at >= snap.at - minutes * 60);
  return (
    <>
      <section className="row">
        <b>
          {connected
            ? "● Live connection"
            : "Reconnecting · snapshot may be stale"}
        </b>
        {snap.simulation ? "Simulation" : "Local"} time · {date(snap.at)}
        <input
          style={{ width: 235 }}
          placeholder="Site, region or unit"
          aria-label="Search equipment"
          value={query}
          onChange={(e) => search(e.target.value)}
        />
        <select
          style={{ width: 135 }}
          aria-label="Status"
          onChange={(e) => filter(e.target.value)}
        >
          {["All", "Normal", "Critical", "Stale"].map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      </section>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {["Facilities", "Sensors", "Critical", "Stale"].map((s, i) => (
          <article key={s}>
            <small>{s}</small>
            <div
              style={{
                fontSize: 30,
                fontWeight: 700,
                color: i === 2 ? "#b83927" : "#105c61",
              }}
            >
              {i === 0
                ? new Set(units.map((r: any) => r.site)).size
                : i === 1
                  ? units.length
                  : units.filter((r: any) => r.status === s).length}
            </div>
          </article>
        ))}
      </div>
      <section className="row">
        {[
          ["Open incidents", units.filter((r: any) => r.incident).length],
          ["Doses", units.reduce((n: number, r: any) => n + r.doses, 0)],
          ["Held doses", units.reduce((n: number, r: any) => n + r.held, 0)],
          ["In transit", units.filter((r: any) => r.transit).length],
          ["Predicted risks", units.filter((r: any) => r.forecast).length],
        ].map(([label, count]) => (
          <span key={label}>
            {label} <b>{count}</b>
          </span>
        ))}
      </section>
      {units.some((r: any) => r.incident) && (
        <section>
          <h2>Response queue</h2>
          {units
            .filter((r: any) => r.incident)
            .map((r: any) => (
              <p key={r.unit}>
                <b>
                  #{r.incident.id} · {r.unit} · {r.incident.severity}
                </b>{" "}
                · {r.incident.reason} · {displayName(r.incident.owner)} ·{" "}
                {r.incident.state}
              </p>
            ))}
        </section>
      )}
      <section>
        <h2>Equipment status</h2>
        {!units.length ? (
          "No matching equipment"
        ) : (
          <table>
            <thead>
              <tr>
                {[
                  "Unit",
                  "Facility",
                  "Status",
                  "Advisory",
                  "Last °C",
                  "Limits °C",
                  "Power",
                  "Door",
                  "Humidity",
                  "Battery",
                  "Last reading",
                  "Source",
                ].map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {units.map((r: any) => {
                const a = r.history.at(-1);
                return (
                  <tr key={r.unit}>
                    <td>
                      <button onClick={() => choose(r.unit)}>{r.unit}</button>
                    </td>
                    <td>{r.site}</td>
                    <td>{r.status}</td>
                    <td>
                      {r.forecast
                        ? r.forecast.seconds + " s to limit"
                        : "Unavailable"}
                    </td>
                    <td>{a?.temp.toFixed(2) ?? "—"}</td>
                    <td>
                      {r.low} to {r.high}
                    </td>
                    <td>{a ? (a.power ? "On" : "Off") : "—"}</td>
                    <td>{a ? (a.door ? "Open" : "Closed") : "—"}</td>
                    <td>{a ? a.humidity + "%" : "—"}</td>
                    <td>{a ? a.battery + "%" : "—"}</td>
                    <td>{a ? date(a.at) : "—"}</td>
                    <td>{a?.source}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </section>
      {x && (
        <section>
          <h2>{x.unit} · Temperature °C</h2>
          <select
            style={{ width: 180 }}
            aria-label="Window"
            value={minutes}
            onChange={(e) => range(+e.target.value)}
          >
            {[1, 5, 15, 60, 1440].map((n) => (
              <option value={n} key={n}>
                {n} minutes
              </option>
            ))}
          </select>
          {x.forecast && (
            <p>
              Trend {x.forecast.rate} °C/min · residual RMS {x.forecast.spread}{" "}
              °C · check power and door before the projected crossing.
            </p>
          )}
          <small>Latest 120 samples</small>
          {!history.length ? (
            <p>No readings in this interval</p>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={history}>
                <CartesianGrid vertical={false} stroke="#dae6eb" />
                <XAxis
                  dataKey="at"
                  tickFormatter={(s) => new Date(s * 1000).toLocaleTimeString()}
                  minTickGap={50}
                />
                <YAxis domain={["auto", "auto"]} />
                <Tooltip labelFormatter={(s) => date(Number(s))} />
                {[x.low, x.high].map((v) => (
                  <ReferenceLine
                    key={v}
                    y={v}
                    stroke="#b83927"
                    strokeDasharray="5 5"
                    ifOverflow="extendDomain"
                  />
                ))}
                <Line
                  dataKey="temp"
                  stroke="#008274"
                  strokeWidth={3}
                  dot={history.length < 10}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </section>
      )}
    </>
  );
}
