import { displayName } from "./demoNames";
import { useEffect, useState } from "react";
import { api } from "./Console";

type Field = { enum?: string[]; type: string; default?: any };
type Spec = {
  path: string;
  fields: Record<string, Field>;
  values: Record<string, any>;
};
const label = (s: string) =>
  s.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
export default function Workspace({
  page,
  run,
}: {
  page: string;
  run: (task: () => Promise<void>) => void;
}) {
  const [search, filter] = useState("");
  const [data, set] = useState<any>(),
    [message, say] = useState("");
  async function load() {
    set(await api(page.toLowerCase()));
  }
  useEffect(() => {
    run(load);
    const timer = setInterval(() => run(load), 4000);
    return () => clearInterval(timer);
  }, []);
  if (!data) return <p>Loading records…</p>;
  return (
    <>
      {message && <section role="status">{message}</section>}
      {data.forms?.map((form: Spec) => (
        <section key={form.path + JSON.stringify(form.values)}>
          <h2>{label(form.path)}</h2>
          {form.path === "simulation" && (
            <p>
              Use Start on an empty run. To clear demo history and restore the
              training lot choose Reset and type RESET-DEMO below. Times are
              simulated Unix seconds. Audit timestamps use the actual clock.
            </p>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const el = e.currentTarget;
              const obj = Object.fromEntries(new FormData(el));
              if (
                (obj.action === "Reset" ||
                  ["decisions", "custody", "shipments", "adjustments"].includes(
                    form.path,
                  )) &&
                !confirm(
                  obj.action === "Reset"
                    ? "Clear demo requests, quotes, cases, tracking links, readings, inventory, shipments and incidents?"
                    : "Confirm " +
                        form.path +
                        " · " +
                        Object.values(obj).join(" / "),
                )
              )
                return;
              run(async () => {
                say("");
                const result = await api(form.path, obj);
                say(result.message || "Saved");
                el.reset();
                await load();
              });
            }}
          >
            {Object.entries(form.fields).map(([name, f]) => {
              const options = f.type === "boolean" ? ["false", "true"] : f.enum;
              const value = form.values[name] ?? f.default ?? "";
              return (
                <label key={name}>
                  {label(name)}
                  {name === "carrier" && location.port === "8010" ? (
                    <select name={name}>
                      {[
                        "East",
                        "West",
                        "Regional",
                        "Depot",
                        "District",
                        "Factory",
                      ].map((s) => (
                        <option key={s} value={"TO" + s}>
                          {s} driver
                        </option>
                      ))}
                    </select>
                  ) : options ? (
                    <select name={name} defaultValue={String(value)}>
                      {options.map((o) => (
                        <option key={o}>{o}</option>
                      ))}
                    </select>
                  ) : (
                    <input
                      name={name}
                      required
                      defaultValue={value}
                      readOnly={name === "version"}
                      type={
                        ["integer", "number"].includes(f.type)
                          ? "number"
                          : "text"
                      }
                      step={f.type === "integer" ? 1 : "any"}
                    />
                  )}
                </label>
              );
            })}
            <button>Save {label(form.path)}</button>
          </form>
        </section>
      ))}
      <label>
        Search records
        <input
          className="mb-4"
          value={search}
          onChange={(e) => filter(e.target.value)}
        />
      </label>
      {Object.keys(data)
        .filter((k) => k !== "forms")
        .map((k) => (
          <section key={k}>
            <h2>{label(k)}</h2>
            {!data[k].length ? (
              <p>No records yet.</p>
            ) : (
              <table>
                <thead>
                  <tr>
                    {Object.keys(data[k][0]).map((s) => (
                      <th key={s}>{label(s)}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data[k]
                    .filter((r: any) =>
                      Object.values(r)
                        .join(" ")
                        .toLowerCase()
                        .includes(search.toLowerCase()),
                    )
                    .map((r: any, i: number) => (
                      <tr key={i}>
                        {Object.values(r).map((v: any, j) => (
                          <td key={j}>
                            {typeof v === "number" &&
                            [
                              "at",
                              "created",
                              "opened",
                              "closed",
                              "deadline",
                              "since",
                              "virtual",
                              "last_sample_utc",
                            ].includes(Object.keys(r)[j])
                              ? new Date(v * 1000).toLocaleString()
                              : [
                                    "owner",
                                    "officer",
                                    "carrier",
                                    "approved",
                                    "cosigned",
                                    "actor",
                                    "technician",
                                  ].includes(Object.keys(r)[j])
                                ? displayName(String(v ?? "—"))
                                : String(v ?? "—")}
                          </td>
                        ))}
                      </tr>
                    ))}
                </tbody>
              </table>
            )}
          </section>
        ))}
    </>
  );
}
