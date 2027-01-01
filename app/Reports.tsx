import { useState, useEffect } from "react";
import Alerts from "./Alerts";
import { api } from "./Console";

export default function Reports({ admin, run }: { admin: boolean; run: any }) {
  const [query, set] = useState(""),
    [preview, stage] = useState<any>(),
    [data, show] = useState<any>(),
    [speed, rate] = useState("1");
  useEffect(() => {
    run(async () => show(await api("reports?" + query)));
  }, [query]);
  const items = data?.Records;
  return (
    <>
      <details>
        <summary>Shipment notification and escalation history</summary>
        <Alerts go={() => {}} readOnly />
      </details>
      {admin && data?.demo && (
        <section>
          <h2>CSV replay · Training only</h2>
          <p>
            Reset the previous run first. Use UTF-8 headers
            sensor_id,message_id,observed_at,temperature_c with registered
            sensors and Unix seconds.
          </p>
          <input
            type="file"
            aria-label="Reading file"
            accept=".csv"
            onChange={(e) => {
              const file = e.target.files?.[0];
              stage(null);
              if (file)
                run(async () => {
                  const res = await fetch("/api/v1/imports", {
                    method: "POST",
                    body: file,
                    headers: { "X-VaxGuard": "1" },
                  });
                  const result = await res.json();
                  if (!res.ok) throw Error(result.detail);
                  stage(result);
                });
            }}
          />
          {preview && (
            <>
              <p>
                Valid {preview.accepted} · Invalid rows{" "}
                {preview.errors.join(", ") || "none"}
              </p>
              <pre>{preview.preview.join("\n")}</pre>
              <select
                aria-label="Replay speed"
                value={speed}
                onChange={(e) => rate(e.target.value)}
              >
                <option value="1">1×</option>
                <option value="60">60×</option>
              </select>
              <button
                disabled={!!preview.errors.length}
                onClick={() =>
                  run(async () => {
                    await api("imports/" + preview.digest + "/" + speed, {});
                    stage(null);
                    alert("Started replay");
                  })
                }
              >
                Replay file
              </button>
            </>
          )}
        </section>
      )}
      <section>
        <h2>Historical reports</h2>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            const params = new URLSearchParams();
            f.forEach((v, k) => {
              if (v)
                params.set(
                  k,
                  k === "start" || k === "end"
                    ? String(new Date(String(v)).getTime() / 1000)
                    : String(v),
                );
            });
            params.set("refresh", String(Date.now()));
            set(params.toString());
          }}
        >
          <label>
            Report
            <select name="kind">
              {[
                "temperature",
                "compliance",
                "equipment",
                "facility",
                "incidents",
                "response",
                "maintenance",
                "expiry",
                "excursions",
                "stock",
                "exposure",
                "shipments",
                "forecast",
              ].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
          <label>
            Facility
            <input name="site" />
          </label>
          <label>
            From
            <input type="datetime-local" name="start" />
          </label>
          <label>
            Until
            <input type="datetime-local" name="end" />
          </label>
          <button>Apply</button>
        </form>
        <a className="underline" href={"/api/v1/reports?export=true&" + query}>
          Download filtered CSV
        </a>{" "}
        · Latest 1,000 results · Unix seconds
        {items?.length ? (
          <table>
            <thead>
              <tr>
                {Object.keys(items[0]).map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {items.map((x: any, i: number) => (
                <tr key={i}>
                  {Object.values(x).map((v, j) => (
                    <td key={j}>{String(v ?? "—")}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No matching records.</p>
        )}
      </section>
    </>
  );
}
