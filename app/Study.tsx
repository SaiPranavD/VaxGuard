import { useState, useEffect } from "react";
import { api } from "./Console";

export default function Study({ page, run }: { page: string; run: any }) {
  const [data, set] = useState<any>(),
    [lot, setLot] = useState("");
  const qr = page === "Passport";
  useEffect(() => {
    const key = new URLSearchParams(location.search).get("lot");
    if (qr && key) {
      setLot(key);
      run(async () =>
        set(await api("passport?lot=" + encodeURIComponent(key))),
      );
    }
  }, []);
  return (
    <>
      <section>
        <h2>{qr ? "Batch passport" : "Compare two response times"}</h2>
        <p>
          {qr
            ? "QR links open this local record after sign-in. Only authorized stock slices are shown."
            : "Replay one synthetic temperature trace twice. Assume transfer to compatible storage at the chosen delay from the first breach. Dose-minutes describe exposure only. No stock is moved."}
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const params = new URLSearchParams();
            new FormData(e.currentTarget).forEach((v, k) =>
              params.set(k, String(v)),
            );
            run(async () => {
              set(null);
              const r = await api(page.toLowerCase() + "?" + params.toString());
              set(qr ? r : { Comparison: r });
            });
          }}
        >
          {qr ? (
            <label>
              Batch number
              <input
                name="lot"
                value={lot}
                onChange={(e) => {
                  set(null);
                  setLot(e.target.value);
                }}
                required
              />
            </label>
          ) : (
            <>
              <label>
                Simulated sensor
                <input name="sensor" defaultValue="SA" />
              </label>
              <label>
                First delay (s)
                <input name="first" type="number" defaultValue={30} />
              </label>
              <label>
                Second delay (s)
                <input name="second" type="number" defaultValue={120} />
              </label>
              <label>
                Doses
                <input name="quantity" type="number" defaultValue={50} />
              </label>
            </>
          )}
          <button>{qr ? "Look up" : "Compare"}</button>
        </form>
        {data && qr && (
          <img
            alt="Local passport QR"
            width="180"
            src={"/api/v1/passport?qr=true&lot=" + encodeURIComponent(lot)}
          />
        )}
      </section>
      {data &&
        Object.entries(data).map(([k, v]: any) => (
          <section key={k}>
            <h2>{k}</h2>
            {v.length ? (
              <table>
                <thead>
                  <tr>
                    {Object.keys(v[0]).map((x) => (
                      <th key={x}>{x}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {v.map((x: any, i: number) => (
                    <tr key={i}>
                      {Object.values(x).map((y, j) => (
                        <td key={j}>{String(y ?? "—")}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              "No records"
            )}
          </section>
        ))}
    </>
  );
}
