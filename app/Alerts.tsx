import { useEffect, useState } from "react";
import { api } from "./Console";
import { displayName } from "./demoNames";
const date = (t: number) => new Date(t * 1000).toLocaleString();
export default function Alerts({
  go,
  code,
  compact = false,
  readOnly = false,
}: {
  go: (s: string) => void;
  code?: string;
  compact?: boolean;
  readOnly?: boolean;
}) {
  const [feed, set] = useState<any>(),
    [error, fail] = useState("");
  async function load() {
    try {
      set(await api("watches"));
    } catch {
      fail("Alert refresh unavailable");
    }
  }
  useEffect(() => {
    load();
    const timer = setInterval(load, 2000);
    return () => clearInterval(timer);
  }, []);
  const items = (feed?.items || []).filter(
    (x: any) => !code || x.code === code,
  );
  return (
    <>
      {error && <p role="alert">{error}</p>}
      {items
        .filter((x: any) => !compact || !x.recovered || !x.ack)
        .map((x: any) => {
          const left = Math.max(0, x.due - feed.clock);
          const timer =
            Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0");
          return (
            <section key={x.id}>
              <h2>
                #{x.code} · {x.kind} · {x.vehicle}
              </h2>
              <p>
                {date(x.opened)} ·{" "}
                {x.temp == null
                  ? "Temperature unknown"
                  : x.temp.toFixed(2) + " °C"}{" "}
                · Allowed {x.low}–{x.high} °C
              </p>
              <p className="held">
                {x.escalated
                  ? "Escalated " + date(x.escalated)
                  : x.recovered && x.ack
                    ? "Quality review required"
                    : "Supervisor due in " + timer}{" "}
                · {x.ack ? "Acknowledged" : "Awaiting acknowledgement"}
              </p>
              {x.recovered && (
                <p>Recovered {date(x.recovered)} · Check quality disposition</p>
              )}
              {compact ? (
                <button onClick={() => go("Alerts")}>View incident</button>
              ) : (
                <>
                  {!readOnly && x.canAct && (
                    <form
                      onSubmit={async (e) => {
                        e.preventDefault();
                        const form = e.currentTarget;
                        const ack =
                          (
                            e.nativeEvent as SubmitEvent
                          ).submitter?.getAttribute("value") === "ack";
                        try {
                          await api("watches/" + x.id, {
                            note: new FormData(form).get("note"),
                            acknowledge: ack,
                          });
                          form.reset();
                          fail("");
                          await load();
                        } catch {
                          fail("Response could not be saved");
                        }
                      }}
                    >
                      <label>
                        Response or corrective action
                        <input name="note" maxLength={64} required />
                      </label>
                      {x.canAck && !x.ack && (
                        <button value="ack">Acknowledge</button>
                      )}
                      <button value="action">Record action</button>
                    </form>
                  )}
                  <h3>Notification and response history</h3>
                  {x.events.map((e: any) => (
                    <p key={e.id}>
                      {date(e.at)} · {displayName(e.actor)} · {e.action} ·{" "}
                      {e.delivery || "Recorded"}
                    </p>
                  ))}
                </>
              )}
            </section>
          );
        })}
      {!compact && feed && !items.length && (
        <p>No shipment incidents in scope.</p>
      )}
    </>
  );
}
