"use client";
import { useState, useEffect } from "react";
import { Intake, Requests } from "./Requests";
import { api } from "./Console";

export function Organizations({ run }: { run: any }) {
  const [list, set] = useState<any[]>([]);
  async function load() {
    set(await api("employee/memberships"));
  }
  useEffect(() => {
    run(load);
  }, []);
  return (
    <section>
      <h2>Customer access</h2>
      <p>
        Verify the organization before using its exact name. Membership grants
        access to its shared records.
      </p>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const el = e.currentTarget;
          run(async () => {
            await api(
              "employee/memberships",
              Object.fromEntries(new FormData(el)),
            );
            el.reset();
            await load();
          });
        }}
      >
        <label>
          Organization
          <input name="org" required />
        </label>
        <label>
          Username
          <input name="login" required />
        </label>
        <label>
          Temporary password
          <input required name="password" minLength={12} type="password" />
        </label>
        <button>Add customer</button>
      </form>
      {list.map((r) => (
        <p className="row my-3" key={r.login}>
          {r.org} · {r.login}
          <button
            onClick={() =>
              run(async () => {
                if (confirm("Change access for " + r.login + "?")) {
                  await api(
                    "employee/memberships/" + r.login,
                    { active: !r.active },
                    "PATCH",
                  );
                  await load();
                }
              })
            }
          >
            {r.active ? "Revoke" : "Enable"}
          </button>
        </p>
      ))}
    </section>
  );
}

export default function Portal() {
  const [me, set] = useState<any>(),
    [error, fail] = useState("");
  const [tracking, track] = useState(""),
    [challenge, ask] = useState(""),
    [busy, wait] = useState(false),
    [demo, training] = useState(false);
  const [path, route] = useState("");
  useEffect(() => {
    route(location.pathname);
    training(location.port === "8010");
  }, []);
  useEffect(() => {
    if (me && new URLSearchParams(location.search).get("next") === "book")
      location.replace("/book");
  }, [me]);

  async function run(task: any) {
    fail("");
    try {
      await task();
    } catch (e) {
      fail((e as Error).message);
    }
  }
  useEffect(() => {
    const clear = () => set(null);
    window.addEventListener("signedout", clear);
    api("customer/sessions/current").then(set).catch(clear);
    return () => window.removeEventListener("signedout", clear);
  }, []);
  return (
    <>
      <header>
        <a href="/">✚ VaxGuard AI</a>
        <a href="/customer">My requests</a>
        <a href="/support">Support</a>
        <strong>Customer portal</strong>
        {me && (
          <>
            {demo && me.login === "clinic" ? "Customer" : me.login}
            <button
              onClick={() =>
                run(async () => {
                  await api("customer/sessions/current", undefined, "DELETE");
                  set(null);
                })
              }
            >
              Sign out
            </button>
          </>
        )}
      </header>
      <main className="customerMain">
        <small className="portal-label">
          VAXGUARD AI &nbsp; / &nbsp; SIMULATED HEALTHCARE LOGISTICS
        </small>
        {error && <div role="alert">{error}</div>}
        {path === "/track" ? (
          <section>
            <h1>Track your shipment</h1>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const form = e.currentTarget;
                const body = Object.fromEntries(new FormData(form));
                track("");
                wait(true);
                run(async () => {
                  try {
                    const r = await api(
                      "public/track",
                      challenge ? { ...body, challenge } : body,
                    );
                    if (r.challenge) {
                      ask(r.challenge);
                      return;
                    }
                    if (r.phase) {
                      ask("");
                      form.reset();
                      track(
                        r.phase +
                          " · " +
                          new Date(r.at * 1000).toLocaleString() +
                          (r.simulation ? " · Simulated" : ""),
                      );
                    } else track(r.detail);
                  } finally {
                    wait(false);
                  }
                });
              }}
            >
              <label>
                Tracking code
                <input
                  name="code"
                  placeholder="6 digits"
                  inputMode="numeric"
                  required
                  pattern="[0-9]{6}"
                  maxLength={6}
                  readOnly={!!challenge || busy}
                />
              </label>
              {challenge && (
                <>
                  <p>
                    If the number is valid, check the{" "}
                    <a href="/customer" target="_blank" rel="noopener">
                      owner inbox ↗
                    </a>{" "}
                    for request {challenge.slice(0, 6)}. Valid for 5 minutes and
                    3 attempts.
                  </p>
                  <label>
                    Owner OTP
                    <input
                      name="otp"
                      required
                      pattern="[0-9]{4}"
                      inputMode="numeric"
                      maxLength={4}
                      autoComplete="one-time-code"
                    />
                  </label>
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => {
                      ask("");
                      track("");
                    }}
                  >
                    Start over
                  </button>
                </>
              )}
              <button disabled={busy}>
                {challenge ? "Verify OTP" : "Send OTP"}
              </button>
            </form>
            <output>{tracking}</output>
          </section>
        ) : path === "/book" || path === "/quote" || path === "/support" ? (
          <Intake
            key={me?.login || "guest"}
            org={me?.org}
            kind={
              path === "/book"
                ? "bookings"
                : path === "/quote"
                  ? "quotes"
                  : "cases"
            }
          />
        ) : me ? (
          <>
            <h1>{me.org}</h1>
            <Requests role="customer" org={me.org} run={run} />
          </>
        ) : (
          <section className="login">
            {path === "/book" && (
              <p>
                Sign in to submit a booking. Your selected service will carry
                over.
              </p>
            )}
            <small>ORGANIZATION ACCESS</small>
            <h1>Customer sign in</h1>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const data = Object.fromEntries(new FormData(e.currentTarget));
                run(async () => set(await api("customer/sessions", data)));
              }}
            >
              <label>
                Username
                <input
                  key={String(demo)}
                  name="login"
                  required
                  defaultValue={demo ? "customer" : ""}
                  autoComplete="username"
                />
              </label>
              <label>
                Password
                <input
                  type="password"
                  name="password"
                  required
                  autoComplete="current-password"
                />
              </label>
              <button>Sign in</button>
            </form>
            <p>Use the account issued by your administrator.</p>
          </section>
        )}
      </main>
      <footer>Academic demonstration · Simulated logistics only</footer>
    </>
  );
}
