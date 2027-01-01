import { useEffect, useState } from "react";
import { api } from "./Console";
export default function Fleet({ go }: { go: (s: string) => void }) {
  const [rows, set] = useState<any[]>([]),
    [q, search] = useState(""),
    [err, fail] = useState(false);
  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const data = await api("transport");
        if (active) {
          set(data.Manifests);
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
  }, []);
  const list = rows
    .filter((x) => x.tracking_code.includes(q.trim()))
    .sort(
      (a, b) =>
        Number(a.status === "Available") - Number(b.status === "Available"),
    );
  return (
    <>
      {err && <p role="alert">Refresh failed · data may be stale</p>}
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
      <section>
        <h2>Shipment tracking</h2>
        <input
          aria-label="Tracking ID"
          placeholder="Search six-digit tracking ID"
          value={q}
          onChange={(e) => search(e.target.value)}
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
                  <button onClick={() => go("Transport")}>
                    {r.tracking_code}
                  </button>
                </td>
                <td>
                  {r.sender} → {r.receiver}
                </td>
                <td>{r.vehicle}</td>
                <td>{r.lot}</td>
                <td>{r.qty}</td>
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
