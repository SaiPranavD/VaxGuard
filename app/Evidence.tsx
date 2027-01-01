import { useEffect, useState } from "react";
import { api } from "./Console";
const date = (n: number) => new Date(n * 1000).toLocaleString();

export default function Evidence({
  reference,
  run,
}: {
  reference: string;
  run: any;
}) {
  const [data, set] = useState<any>(),
    [key, show] = useState<any>(),
    [open, toggle] = useState(false);
  const path = "customer/shipments/" + reference;
  async function refresh() {
    set(await api(path));
  }
  useEffect(() => {
    if (!open) return;
    run(refresh);
    const t = setInterval(() => refresh().catch(() => set(null)), 3000);
    return () => clearInterval(t);
  }, [open]);
  return (
    <details onToggle={(e) => toggle(e.currentTarget.open)}>
      <summary>Track shipment and manage sharing</summary>
      {open && data && (
        <>
          <h3>
            {data.profile.state} · {data.profile.low} to {data.profile.high} °C
          </h3>
          <ol>
            {data.milestones.map((m: any, i: number) => (
              <li key={i}>
                {date(m.at)} · {m.phase}
              </li>
            ))}
          </ol>
          <p>
            Receipt does not clear a quality hold. Times follow the shipment
            clock.
          </p>
          {data.stale && <strong>Telemetry missing or stale</strong>}
          {data.history.length ? (
            <div style={{ maxHeight: 250, overflow: "auto" }}>
              <table>
                <caption>
                  Most recent 500 vehicle samples · dispatch to receipt
                </caption>
                <thead>
                  <tr>
                    <th>Time</th>
                    <th>°C</th>
                    <th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {data.history.map((x: any, i: number) => (
                    <tr key={i}>
                      <td>
                        {x.gap && "Gap before "} {date(x.at)}
                      </td>
                      <td>
                        {x.temp}{" "}
                        {(x.temp < data.profile.low ||
                          x.temp > data.profile.high) &&
                          " · Outside range"}
                      </td>
                      <td>{x.source}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p>No in-transit samples yet.</p>
          )}
          <button
            onClick={() =>
              run(async () => {
                show(await api(path + "/shares", {}));
                await refresh();
              })
            }
          >
            Create 24-hour tracking code
          </button>
          {key && (
            <p>
              Copy code #{key.id} now · <code>{key.code}</code>
            </p>
          )}
          {data.shares.map((s: any) => (
            <p key={s.id}>
              Code #{s.id} expires {date(s.expires)}{" "}
              <button
                onClick={() =>
                  run(async () => {
                    await api(path + "/shares/" + s.id, undefined, "DELETE");
                    if (key?.id === s.id) show(null);
                    await refresh();
                  })
                }
              >
                Revoke
              </button>
            </p>
          ))}
        </>
      )}
    </details>
  );
}
