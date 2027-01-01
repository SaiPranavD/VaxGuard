"use client";
import { useEffect, useState } from "react";
import Evidence from "./Evidence";
import { api } from "./Console";

const services = [
  "Healthcare logistics",
  "Cold chain solutions",
  "Transport and storage",
  "Temperature monitoring",
];
const when = (n: number) => new Date(n * 1000).toLocaleString();
const inputs = (el: HTMLFormElement): any =>
  Object.fromEntries(new FormData(el));

export function Intake({
  kind,
  org = "",
  done = () => {},
}: {
  kind: string;
  org?: string;
  done?: () => void;
}) {
  const [signin, ask] = useState(false);
  const [sites, set] = useState<string[]>([]),
    [result, show] = useState<any>(),
    [error, fail] = useState(""),
    [service, select] = useState(0),
    [busy, wait] = useState(false);
  const [key, change] = useState("");
  useEffect(() => {
    change(crypto.randomUUID());
    select(Number(new URLSearchParams(location.search).get("service")) || 0);
    api("public/sites")
      .then(set)
      .catch((e) => fail(e.message));
  }, []);
  useEffect(() => {
    if (!sites.length || kind !== "bookings" || !org) return;
    const draft = sessionStorage.getItem("vgBookingDraft");
    if (!draft) return;
    const fields = JSON.parse(draft);
    select(Math.max(0, services.indexOf(fields.service)));
    for (const [k, v] of Object.entries(fields)) {
      const el = document.querySelector<HTMLInputElement>(
        '.intake [name="' + k.replace(/[^a-z]/g, "") + '"]',
      );
      if (el && typeof v === "string")
        el.value = ["pickup", "until"].includes(k)
          ? new Date(
              new Date(v).getTime() - new Date(v).getTimezoneOffset() * 60000,
            )
              .toISOString()
              .slice(0, 16)
          : v;
    }
  }, [sites, org, kind]);
  const support = kind === "cases",
    booking = kind === "bookings";
  async function submit(el: HTMLFormElement) {
    fail("");
    wait(true);
    try {
      const { site, company, contact, ...data } = inputs(el);
      if (!support) {
        for (const k of ["pickup", "until"])
          data[k] = new Date(data[k]).toISOString();
      }
      if (!data.related) delete data.related;
      const body = {
        key,
        site,
        company,
        contact,
        ...(support ? data : { journey: data }),
      };
      if (booking && !org) {
        sessionStorage.setItem(
          "vgBookingDraft",
          JSON.stringify({ site, ...data }),
        );
        ask(true);
        return;
      }
      if (
        booking &&
        !confirm(
          "Submit a simulated booking for " +
            data.units +
            " doses from " +
            site +
            " to " +
            data.destination +
            "? Inventory will require staff review.",
        )
      )
        return;
      const r = await api((booking ? "customer/" : "public/") + kind, body);
      if (booking) sessionStorage.removeItem("vgBookingDraft");
      show(r);
      done();
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <section>
      <h1>
        {support
          ? "Customer support"
          : booking
            ? "Book a shipment"
            : "Request a quote"}
      </h1>
      {signin ? (
        <p>
          Your route and package details are saved in this tab.{" "}
          <a href="/customer?next=book">Sign in to review and submit →</a>
        </p>
      ) : result ? (
        <>
          <p role="status">
            {result.message} · <b>{result.ref}</b>
          </p>
          {result.claim && (
            <p>
              Save your private claim code now. After staff verify your
              organization, link this reference in the Customer portal within
              seven days. <code>{result.claim}</code>
            </p>
          )}
          <a href="/customer">Customer portal →</a>{" "}
          <button
            onClick={() => {
              show(null);
              change(crypto.randomUUID());
            }}
          >
            New request
          </button>
        </>
      ) : (
        <>
          <p>
            Simulated service. Use fictional business details only. Never enter
            patient information.
          </p>
          {error && <div role="alert">{error}</div>}
          {!sites.length ? (
            <p>
              Waiting for registered facilities. An administrator must register
              the service sites first.
            </p>
          ) : (
            <form
              className="intake"
              onSubmit={(e) => {
                e.preventDefault();
                submit(e.currentTarget);
              }}
            >
              {(!booking || !!org) && (
                <>
                  <label>
                    Organization
                    <input
                      required
                      name="company"
                      readOnly={!!org}
                      defaultValue={org}
                    />
                  </label>
                  <label>
                    Business email
                    <input name="contact" type="email" required />
                  </label>
                </>
              )}
              <label>
                Origin facility
                <select name="site">
                  {sites.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
              {support ? (
                <>
                  <label>
                    Topic
                    <input name="topic" required />
                  </label>
                  <label>
                    Message
                    <textarea name="description" required maxLength={500} />
                  </label>
                  {org && (
                    <label>
                      Related reference (optional)
                      <input name="related" />
                    </label>
                  )}
                </>
              ) : (
                <>
                  <label>
                    Destination
                    <select name="destination" defaultValue={sites.at(-1)}>
                      {sites.map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Service
                    <select
                      name="service"
                      value={services[service]}
                      onChange={(e) => select(e.target.selectedIndex)}
                    >
                      {services.map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Product
                    <input
                      required
                      name="product"
                      placeholder="Practice vaccine"
                    />
                  </label>
                  <label>
                    Packages
                    <input type="number" name="packages" min="1" required />
                  </label>
                  <label>
                    Total doses
                    <input type="number" min="1" required name="units" />
                  </label>
                  <label>
                    Minimum °C
                    <input type="number" step="any" required name="low" />
                  </label>
                  <label>
                    Maximum °C
                    <input type="number" step="any" required name="high" />
                  </label>
                  <label>
                    Earliest pickup (local)
                    <input type="datetime-local" required name="pickup" />
                  </label>
                  <label>
                    Latest pickup (local)
                    <input type="datetime-local" required name="until" />
                  </label>
                </>
              )}
              <button disabled={busy}>
                {booking && !org
                  ? "Prepare booking"
                  : "Submit " +
                    (support ? "case" : booking ? "booking" : "quote request")}
              </button>
            </form>
          )}
        </>
      )}
    </section>
  );
}

export function Requests({
  role,
  org,
  run,
}: {
  role: string;
  org?: string;
  run: any;
}) {
  const staff = role !== "customer";
  const [items, set] = useState<any[]>([]),
    [codes, setCodes] = useState<any[]>([]),
    [inbox, mail] = useState<any[]>([]),
    [msg, say] = useState(""),
    [filter, search] = useState("");
  async function load() {
    const result = await api(staff ? "employee/requests" : "customer/requests");
    set(staff ? result : result.items);
    if (!staff) {
      mail(result.inbox);
      setCodes(result.challenges);
    }
  }
  useEffect(() => {
    run(load);
    const timer = setInterval(
      () => load().catch(() => say("Refresh unavailable")),
      3000,
    );
    return () => clearInterval(timer);
  }, []);
  function send(path: string, data: any) {
    run(async () => {
      const result = await api(path, data);
      say(result.message);
      await load();
    });
  }
  return (
    <>
      {msg && <p role="status">{msg}</p>}
      {!staff && (
        <>
          <section>
            <h2>Customer services</h2>
            <div className="row">
              <a href="/">Home ↗</a>
              <a href="/book">Book a shipment ↗</a>
              <a href="/quote">Request a quote ↗</a>
              <a href="/support">Customer support ↗</a>
            </div>
            <details>
              <summary>Link a verified guest request</summary>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  send("customer/claims", inputs(e.currentTarget));
                  e.currentTarget.reset();
                }}
              >
                <label>
                  Reference
                  <input name="ref" required />
                </label>
                <label>
                  Claim code
                  <input name="secret" type="password" required />
                </label>
                <button>Link request</button>
              </form>
            </details>
          </section>
          <section>
            <h2>Inbox</h2>
            {codes.map((c) => (
              <aside className="otpNotice" key={c.label} role="status">
                <strong>
                  Shipment {c.code} · Request {c.label}
                </strong>
                <p>
                  Tracking OTP <code>{c.otp}</code> · Expires {when(c.expires)}
                </p>
                Only use this code for a request you recognize.{" "}
                <button
                  onClick={() =>
                    run(async () => {
                      await api(
                        "customer/shipments/" + c.ref + "/otp/" + c.id,
                        undefined,
                        "DELETE",
                      );
                      await load();
                    })
                  }
                >
                  Dismiss OTP
                </button>
              </aside>
            ))}
            {inbox
              .filter((n) => !n.seen)
              .map((n) => (
                <p key={n.id} className="row">
                  {n.ref} · {n.body} · {when(n.at)}
                  <button
                    onClick={() => send("customer/inbox/" + n.id + "/read", {})}
                  >
                    Mark read
                  </button>
                </p>
              ))}
            {!codes.length &&
              !inbox.some((n) => !n.seen) &&
              "No unread notifications."}
          </section>
        </>
      )}
      <div className="metrics">
        {["Quote", "Booking", "Support"].map((k) => (
          <button key={k} onClick={() => search(k)}>
            {k}s <b>{items.filter((i) => i.kind === k).length}</b>
          </button>
        ))}
        <button onClick={() => search("")}>
          All requests <b>{items.length}</b>
        </button>
      </div>
      <section>
        <h2>Requests</h2>
        <input
          value={filter}
          aria-label="Filter requests"
          placeholder="Search ref, service or status"
          onChange={(e) => search(e.target.value)}
        />
      </section>
      {!items.length && <p>No requests yet.</p>}
      {items
        .filter((r) =>
          ["Quote", "Booking", "Support"].includes(filter)
            ? r.kind === filter
            : JSON.stringify(r).toLowerCase().includes(filter.toLowerCase()),
        )
        .map((r) => {
          const j = r.details.journey,
            closed = [
              "Converted",
              "Accepted",
              "Declined",
              "Allocated",
              "Withdrawn",
            ].includes(r.state);
          const actions = staff
            ? [
                ...(!r.org ? ["Verify"] : []),
                "Internal",
                ...(role === "FM" && !closed && r.state !== "Closed"
                  ? [
                      "Reply",
                      "Clarification",
                      ...(r.kind === "Quote" ? ["Offer"] : []),
                      r.kind === "Support" ? "Closed" : "Declined",
                    ]
                  : []),
              ]
            : closed
              ? []
              : ["Reply", ...(r.state === "Offer" ? ["Accept"] : [])];
          return (
            <section key={r.ref}>
              <small>
                {r.ref} · {when(r.created)} · {r.site}
              </small>
              <h2>
                {r.kind} · {r.state}
              </h2>
              {r.booking?.code && (
                <p>
                  Tracking code <strong>{r.booking.code}</strong>
                </p>
              )}
              {r.phase && <strong className="phase">{r.phase}</strong>}
              {staff && (
                <p>
                  {r.org || "Unclaimed"} · {r.company} · {r.contact}{" "}
                  {r.verified && " · verified for " + r.verified}
                </p>
              )}
              {j ? (
                <p>
                  {j.service} → {j.destination} · {j.product} · {j.packages}{" "}
                  packages · {j.units} doses · {j.low} to {j.high} °C ·{" "}
                  {new Date(j.pickup).toLocaleString()} –{" "}
                  {new Date(j.until).toLocaleString()}
                </p>
              ) : (
                <p>
                  {r.details.topic} · {r.details.description}{" "}
                  {r.details.related}
                </p>
              )}
              {r.offers.map((o: any) => (
                <p key={o.revision}>
                  Simulated offer v{o.revision} · {o.currency}{" "}
                  {(o.amount / 100).toFixed(2)} · valid until {when(o.expires)}{" "}
                  · {o.terms}
                </p>
              ))}
              {r.messages.map((m: any, i: number) => (
                <p key={i}>
                  {m.private ? "Staff only · " : ""}
                  {m.sender} · {when(m.at)} · {m.body}
                </p>
              ))}
              {!staff && r.booking?.shipment && (
                <Evidence reference={r.ref} run={run} />
              )}
              {r.booking && (
                <p>
                  {r.booking.quote && "From quote " + r.booking.quote}{" "}
                  {staff &&
                    r.booking.shipment &&
                    "Shipment #" + r.booking.shipment}
                </p>
              )}
              {!staff && r.state === "Accepted" && (
                <button
                  onClick={() =>
                    confirm("Book with these exact terms?") &&
                    send("customer/quotes/" + r.ref + "/book", {
                      version: r.version,
                    })
                  }
                >
                  Convert to booking
                </button>
              )}
              {r.kind === "Booking" &&
                !closed &&
                (!staff ? (
                  <button
                    onClick={() =>
                      confirm("Withdraw booking?") &&
                      send("customer/bookings/" + r.ref + "/withdraw", {
                        version: r.version,
                      })
                    }
                  >
                    Withdraw
                  </button>
                ) : (
                  role === "FM" && (
                    <details>
                      <summary>Allocate shipment</summary>
                      <form
                        onSubmit={(e) => {
                          e.preventDefault();
                          if (
                            confirm(
                              "Reserve stock, vehicle and destination capacity?",
                            )
                          )
                            send("employee/bookings/" + r.ref + "/allocate", {
                              ...inputs(e.currentTarget),
                              version: r.version,
                            });
                        }}
                      >
                        <label>
                          Inventory slice
                          <input required type="number" name="slice" />
                        </label>
                        <label>
                          Destination unit
                          <input required name="destination" />
                        </label>
                        <label>
                          Vehicle
                          <input required name="vehicle" />
                        </label>
                        <label>
                          {location.port === "8010"
                            ? "Driver"
                            : "Transport username"}
                          {location.port === "8010" ? (
                            <select name="carrier">
                              <option value={"TO" + r.site}>
                                {r.site} driver
                              </option>
                            </select>
                          ) : (
                            <input required name="carrier" />
                          )}
                        </label>
                        <button>Reserve</button>
                      </form>
                    </details>
                  )
                ))}
              {actions.length > 0 && (
                <ActionForm
                  key={r.version}
                  actions={actions}
                  submit={(body: any) =>
                    send(
                      (staff ? "employee" : "customer") + "/requests/" + r.ref,
                      { ...body, version: r.version },
                    )
                  }
                />
              )}
            </section>
          );
        })}
    </>
  );
}

function ActionForm({ actions, submit }: { actions: string[]; submit: any }) {
  const [a, set] = useState(actions[0]);
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const d = inputs(e.currentTarget);
        if (d.expires) d.expires = new Date(d.expires).toISOString();
        if (
          ["Accept", "Verify", "Offer"].includes(a) &&
          !confirm("Confirm " + a + "?")
        )
          return;
        submit(d);
      }}
    >
      <label>
        Action
        <select name="action" value={a} onChange={(e) => set(e.target.value)}>
          {actions.map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
      </label>
      <label>
        {a === "Verify"
          ? "Verified organization name"
          : a === "Internal"
            ? "Private note"
            : a === "Offer"
              ? "Terms and assumptions"
              : "Message"}
        <input key={a} required name="note" maxLength={500} />
      </label>
      {a === "Offer" && (
        <>
          <label>
            Price in minor units
            <input type="number" min="1" required name="amount" />
          </label>
          <label>
            Currency
            <select name="currency">
              <option>INR</option>
              <option>USD</option>
              <option>EUR</option>
            </select>
          </label>
          <label>
            Expires (local)
            <input type="datetime-local" required name="expires" />
          </label>
        </>
      )}
      <button>{a}</button>
    </form>
  );
}
