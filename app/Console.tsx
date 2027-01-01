"use client";
import { displayName } from "./demoNames";
import { Organizations } from "./Portal";
import { Requests } from "./Requests";
import Study from "./Study";
import Reports from "./Reports";
import Alerts from "./Alerts";
import Fleet from "./Fleet";
import Monitor from "./Monitor";
import Workspace from "./Workspace";
import { useState, useEffect } from "react";

export type User = {
  login: string;
  site: string;
  role: string;
  active?: boolean;
};
export async function api(
  path: string,
  body?: unknown,
  method = body ? "POST" : "GET",
) {
  const r = await fetch("/api/v1/" + path, {
    method,
    headers: { "Content-Type": "application/json", "X-VaxGuard": "1" },
    body: JSON.stringify(body),
  });
  if (r.status === 401 && path !== "sessions")
    window.dispatchEvent(new Event("signedout"));
  const data = await r.json();
  if (!r.ok) throw Error(data.detail || "Request failed");
  return data;
}
const roles = {
  SA: "Super administrator",
  FM: "Facility manager",
  CO: "Cold chain officer",
  TO: "Transport officer",
  MT: "Maintenance technician",
  QC: "Quality control officer",
};
function Access({
  me,
  run,
}: {
  me: User;
  run: (fn: () => Promise<void>) => void;
}) {
  const [list, set] = useState<User[]>([]);
  async function load() {
    set(await api("users"));
  }
  useEffect(() => {
    run(load);
  }, []);
  return (
    <section>
      <h2>Staff access</h2>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const form = e.currentTarget;
          const data = Object.fromEntries(new FormData(form));
          run(async () => {
            await api("users", data);
            form.reset();
            await load();
          });
        }}
      >
        <label>
          Username
          <input required name="login" />
        </label>
        <label>
          Initial password
          <input type="password" required minLength={12} name="password" />
        </label>
        <label>
          Facility ID
          <input required name="site" />
        </label>
        <label>
          Role
          <select name="role" defaultValue="CO">
            {Object.entries(roles).map(([k, v]) => (
              <option value={k} key={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
        <button>Create account</button>
      </form>
      <table>
        <thead>
          <tr>
            <th>Staff</th>
            <th>Facility</th>
            <th>Role</th>
            <th>Access</th>
          </tr>
        </thead>
        <tbody>
          {list.map((x) => {
            const change = (data: Partial<User>) =>
              run(async () => {
                if (
                  confirm(
                    "Change access and end existing sessions for " +
                      x.login +
                      "?",
                  )
                ) {
                  await api(
                    "users/" + x.login,
                    { role: x.role, site: x.site, active: !!x.active, ...data },
                    "PATCH",
                  );
                  await load();
                }
              });
            return (
              <tr key={x.login}>
                <td>{displayName(x.login)}</td>
                <td>{x.site}</td>
                <td>
                  <select
                    aria-label={"Role for " + x.login}
                    disabled={x.login === me.login}
                    value={x.role}
                    onChange={(e) => change({ role: e.target.value })}
                  >
                    {Object.entries(roles).map(([k, v]) => (
                      <option value={k} key={k}>
                        {v}
                      </option>
                    ))}
                  </select>
                </td>
                <td>
                  {x.login === me.login ? (
                    "Current session"
                  ) : (
                    <button onClick={() => change({ active: !x.active })}>
                      {x.active ? "Disable" : "Enable"}
                    </button>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </section>
  );
}

const pages: Record<string, string[]> = {
  SA: [
    "Monitor",
    "Requests",
    "Incidents",
    "Inventory",
    "Transport",
    "Reports",
    "Passport",
    "Registry",
    "Access",
    "System",
  ],
  FM: [
    "Monitor",
    "Requests",
    "Incidents",
    "Inventory",
    "Transport",
    "Reports",
    "Passport",
    "Registry",
  ],
  CO: [
    "Monitor",
    "Incidents",
    "Inventory",
    "Transport",
    "Reports",
    "Passport",
    "Registry",
  ],
  QC: ["Incidents", "Inventory", "Transport", "Passport"],
  MT: ["Incidents"],
  TO: ["Transport"],
};
export default function Page() {
  const [me, set] = useState<User | null>(null),
    [error, fail] = useState(""),
    [page, go] = useState("Monitor");
  const [notice, notify] = useState("");
  useEffect(() => {
    notify("");
    if (!me || !pages[me.role].includes("Incidents")) return;
    let done = false;
    async function update() {
      try {
        const data = await api("incidents");
        const mine = data.Incidents.filter(
          (x: any) =>
            x.owner === me?.login && ["Open", "Escalated"].includes(x.state),
        );
        if (!done)
          notify(
            mine.length
              ? mine.length +
                  " pending · " +
                  mine[0].unit +
                  " · " +
                  mine[0].reason
              : "",
          );
      } catch {
        if (!done) notify("Alert feed unavailable");
      }
    }
    update();
    const timer = setInterval(update, 2500);
    return () => {
      done = true;
      clearInterval(timer);
    };
  }, [me]);
  const [collapsed, collapse] = useState(false);
  const [mode, choose] = useState("operations"),
    [task, selectTask] = useState("FM"),
    [facility, selectFacility] = useState("East");
  const [demo, training] = useState(false);
  useEffect(() => {
    training(location.port === "8010");
  }, []);
  useEffect(() => {
    if (me) {
      go(
        location.search.includes("lot=") && pages[me.role].includes("Passport")
          ? "Passport"
          : pages[me.role].includes("Transport")
            ? "Dashboard"
            : pages[me.role][0],
      );
    }
  }, [me]);
  async function run(task: () => Promise<void>) {
    fail("");
    try {
      await task();
    } catch (e) {
      fail((e as Error).message);
    }
  }
  useEffect(() => {
    const clear = () => {
      set(null);
      go("Monitor");
    };
    window.addEventListener("signedout", clear);
    api("sessions/current").then(set).catch(clear);
    return () => window.removeEventListener("signedout", clear);
  }, []);
  const groups: Record<string, string[]> = {
    Dashboard: ["Dashboard", "Monitor"],
    Shipments: ["Shipments", "Requests", "Transport", "Inventory", "Passport"],
    "Alerts & Incidents": ["Alerts", "Incidents"],
    Reports: ["Reports", "Comparison"],
    Settings: ["Registry", "Access", "System"],
  };
  const allowed = [
    ...(pages[me?.role || ""] || []),
    ...(demo && me?.role === "SA" ? ["Comparison"] : []),
  ];
  if (allowed.includes("Transport"))
    allowed.push("Dashboard", "Shipments", "Alerts");
  const group =
    Object.keys(groups).find((k) => groups[k].includes(page)) || "Dashboard";
  return (
    <div className="employee">
      <header>
        {me && (
          <button
            className="toggle"
            aria-label="Toggle navigation"
            aria-expanded={!collapsed}
            onClick={() => collapse(!collapsed)}
          >
            ☰
          </button>
        )}
        <a href="/">Home</a>
        <strong>
          {demo ? "DEMO · " : ""}✚ VaxGuard <span>AI</span>
        </strong>
        {me && (
          <>
            {allowed.includes("Registry") && (
              <button onClick={() => go("Registry")}>Settings</button>
            )}
            {demo
              ? roles[me.role as keyof typeof roles]
              : me.login + " · " + me.role}{" "}
            · {me.site}
            <button
              onClick={() =>
                run(async () => {
                  await api("sessions/current", undefined, "DELETE");
                  set(null);
                })
              }
            >
              Sign out
            </button>
          </>
        )}
      </header>
      <main className={me && !collapsed ? "withNav" : ""}>
        {error && <div role="alert">{error}</div>}
        {!me ? (
          <section className="login">
            <small>COLD CHAIN OPERATIONS</small>
            <h1>Staff sign in</h1>
            {demo && (
              <p className="guide">
                Choose a task for this simulation. For bookings and tracking,
                use the <a href="/customer">customer portal</a>.
              </p>
            )}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const body = Object.fromEntries(new FormData(e.currentTarget));
                run(async () => set(await api("sessions", body)));
              }}
            >
              {demo && (
                <>
                  <label>
                    Workspace
                    <select
                      value={mode}
                      onChange={(e) => choose(e.target.value)}
                    >
                      <option value="operations">Operations</option>
                      <option value="admin">Admin</option>
                      <option value="custom">Other staff account</option>
                    </select>
                  </label>
                  {mode === "operations" && (
                    <>
                      <label>
                        Task
                        <select
                          value={task}
                          onChange={(e) => selectTask(e.target.value)}
                        >
                          <option value="FM">
                            Manage bookings and deliveries
                          </option>
                          <option value="TO">Drive and dispatch</option>
                          <option value="QC">
                            Review quality and quarantine
                          </option>
                          <option value="CO">Monitor cold storage</option>
                          <option value="MT">Repair equipment</option>
                        </select>
                      </label>
                      <label>
                        Facility
                        <select
                          value={facility}
                          onChange={(e) => selectFacility(e.target.value)}
                        >
                          {[
                            "East",
                            "West",
                            "Regional",
                            "Depot",
                            "District",
                            "Factory",
                          ].map((s) => (
                            <option key={s}>{s}</option>
                          ))}
                        </select>
                      </label>
                    </>
                  )}
                </>
              )}
              {demo && mode !== "custom" ? (
                <input
                  type="hidden"
                  name="login"
                  value={mode === "admin" ? "admin" : task + facility}
                />
              ) : (
                <label>
                  Username
                  <input name="login" autoComplete="username" required />
                </label>
              )}
              <label>
                Password
                <input
                  name="password"
                  type="password"
                  autoComplete="current-password"
                  required
                />
              </label>
              <button>Sign in</button>
            </form>
          </section>
        ) : (
          <>
            {notice && (
              <button
                className="mb-4 !bg-amber-800"
                onClick={() => go("Incidents")}
              >
                {notice}
              </button>
            )}
            <h1>{group}</h1>
            <nav hidden={collapsed} aria-label="Operations">
              <small>WORKSPACE</small>
              {Object.entries(groups)
                .slice(0, 4)
                .map(([key, choices]) => {
                  const first = choices.find((v) => allowed.includes(v));
                  return first ? (
                    <button
                      key={key}
                      className={key === group ? "active" : ""}
                      onClick={() => go(first)}
                    >
                      {key}
                    </button>
                  ) : null;
                })}
            </nav>
            <div className="tools">
              {groups[group]
                .filter(
                  (v) => allowed.includes(v) && v !== group && v !== "Alerts",
                )
                .map((v) => (
                  <button key={v} onClick={() => go(v)}>
                    {v}
                  </button>
                ))}
            </div>
            {["Dashboard", "Shipments"].includes(page) && <Fleet go={go} />}
            {demo && page === "Monitor" && me.role === "SA" && (
              <p className="guide">
                Start a scenario in{" "}
                <button onClick={() => go("System")}>System</button> and return
                here to follow the readings. Use Incidents to inspect
                assignments.
              </p>
            )}
            {page === "Monitor" && ["SA", "FM", "CO"].includes(me.role) && (
              <Monitor />
            )}
            {page === "Reports" && (
              <Reports admin={me.role === "SA"} run={run} />
            )}
            {["Passport", "Comparison"].includes(page) && (
              <Study key={page} page={page} run={run} />
            )}
            {page === "Requests" && <Requests role={me.role} run={run} />}
            {page === "Alerts" && (
              <>
                <div className="tools">
                  {allowed.includes("Inventory") && (
                    <button onClick={() => go("Inventory")}>
                      Quarantine & inventory
                    </button>
                  )}
                  {allowed.includes("Transport") && (
                    <button onClick={() => go("Transport")}>
                      Emergency relocation
                    </button>
                  )}
                </div>
                <section>
                  <h2>Shipment alerts</h2>
                  <Alerts go={go} />
                </section>
              </>
            )}
            {page !== "Alerts" &&
              page !== "Dashboard" &&
              page !== "Shipments" &&
              page !== "Requests" &&
              page !== "Passport" &&
              page !== "Comparison" &&
              page !== "Reports" &&
              page !== "Monitor" &&
              page !== "Access" && (
                <Workspace key={page} page={page} run={run} />
              )}
            {page === "Access" && me.role === "SA" && (
              <>
                <Access me={me} run={run} />
                <Organizations run={run} />
              </>
            )}
          </>
        )}
      </main>
      <footer>Academic demonstration · For training only</footer>
    </div>
  );
}
