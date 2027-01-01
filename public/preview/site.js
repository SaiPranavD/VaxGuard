const dialog = document.querySelector("dialog"),
  content = document.querySelector("#content"),
  title = document.querySelector("#title");
const menu = document.querySelector("#menu"),
  links = document.querySelector("#links");
const services = [
  "Healthcare logistics",
  "Cold chain solutions",
  "Transport and storage",
];
const details = [
  "Register the manufacturer, batch and expiry date. An officer checks the product profile and storage assignment before allocation.",
  "Review measurements against the configured limits. A stale sensor requires investigation. It cannot confirm that a product stayed within range.",
  "Find compatible storage with enough space. The carrier records dispatch and the receiving facility confirms arrival. Any existing quality hold follows the shipment.",
];
services.push("Temperature monitoring");
details.push(
  "Forecasts use recent sensor trends. Alerts remain active when estimates are unavailable. Temperature history begins at dispatch and ends at receipt.",
);
function toggle(open) {
  menu.setAttribute("aria-expanded", String(open));
  links.classList.toggle("show", open);
  menu.textContent = open ? "Close ×" : "Menu +";
}
menu.onclick = () => toggle(!links.classList.contains("show"));
links.onclick = () => toggle(false);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") toggle(false);
});
function button(action, text) {
  return (
    '<button class="cta dark" data-open="' +
    action +
    '">' +
    text +
    " →</button>"
  );
}
function show(name, markup) {
  title.textContent = name;
  content.innerHTML = markup;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}
function openPanel(action, service = 0) {
  if (action === "privacy") {
    show(
      "Privacy",
      "<p>Use fictional details only. Requests and handling records are stored locally. Tracking requires the booking owner’s one-time password.</p>",
    );
    return;
  }
  if (action === "accessibility") {
    show(
      "Accessibility",
      "<p>Use Tab to move between controls, Enter to activate them and Escape to close a dialog. Reduced motion follows your system setting. Shipment evidence includes a table of actual samples.</p>",
    );
    return;
  }
  if (action === "track") {
    show(
      "Track your shipment",
      `<p>Use the six-digit number in your customer portal. Only the booking owner receives the verification code.</p>
      <form><label>Tracking code<input name="code" placeholder="6 digits" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" required autocomplete="off"></label>
      <div hidden><label>Owner OTP<input name="otp" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="one-time-code"></label>
      <a href="/customer" target="_blank" rel="noopener">Open owner inbox ↗</a></div>
      <button class="cta dark">Send OTP →</button><button type="reset" hidden>Start over</button>
      <output aria-live="polite"></output></form>`,
    );
    const form = content.querySelector("form"),
      output = form.querySelector("output"),
      send = form.querySelector("button"),
      reset = form.querySelector("button[type=reset]"),
      box = form.querySelector("div");
    let challenge;
    form.onreset = () => {
      challenge = undefined;
      box.hidden = reset.hidden = true;
      form.elements.code.readOnly = form.elements.otp.required = false;
      send.textContent = "Send OTP →";
      output.textContent = "";
    };
    form.onsubmit = async (e) => {
      e.preventDefault();
      send.disabled = reset.disabled = true;
      const code = form.elements.code.value;
      try {
        const res = await fetch("/api/v1/public/track", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-VaxGuard": "1" },
          body: JSON.stringify(
            challenge
              ? { code, challenge, otp: form.elements.otp.value }
              : { code },
          ),
        });
        if (!res.ok) throw Error();
        const item = await res.json();
        if (item.challenge) {
          challenge = item.challenge;
          form.elements.code.value = code;
          form.elements.code.readOnly = form.elements.otp.required = true;
          box.hidden = reset.hidden = false;
          send.textContent = "Verify OTP →";
          form.elements.otp.focus();
        }
        if (item.phase) {
          form.reset();
          output.textContent =
            (item.simulation ? "Simulation · " : "") +
            item.phase +
            " · " +
            new Date(item.at * 1000).toLocaleString();
        } else {
          output.textContent =
            (item.detail ||
              "If the number is valid, check the owner's inbox.") +
            " Request " +
            challenge.slice(0, 6) +
            " · 5 minutes · 3 attempts.";
        }
      } catch {
        output.textContent = "Unable to check tracking. Try again in a minute.";
      } finally {
        send.disabled = reset.disabled = false;
      }
    };
  } else if (action === "help") {
    show(
      "Customer support",
      '<label>Search help<input type="search" placeholder="Tracking, delay, quote…"></label><details open><summary>Lost your tracking code?</summary><p>Open your shipment in the customer portal. Find the six-digit number on the booking. Verification codes appear only in the booking owner’s inbox.</p></details><details><summary>What if a reading is missing?</summary><p>A reporting gap means the temperature is unknown. Ask the handling team for a review.</p></details><details><summary>Delayed shipment or quote changes?</summary><p>Send your reference to the responsible facility. Changes after allocation need staff review.</p></details><a class="cta dark" href="/support">Open a support case →</a>',
    );
    content.querySelector("input").oninput = (e) =>
      content
        .querySelectorAll("details")
        .forEach(
          (d) =>
            (d.hidden = !d.textContent
              .toLowerCase()
              .includes(e.target.value.toLowerCase())),
        );
  } else
    location.assign(
      "/" + action + (action === "customer" ? "" : "?service=" + service),
    );
}
document.addEventListener("click", (e) => {
  const target = e.target.closest("button");
  if (e.target === dialog || target?.classList.contains("close"))
    dialog.close();
  if (!target) return;
  if (target.dataset.detail !== undefined) {
    const index = Number(target.dataset.detail);
    history.replaceState(null, "", "/services?service=" + index);
    show(
      services[index],
      "<p>" +
        details[index] +
        "</p>" +
        button("quote", "Request a quote") +
        " " +
        button("book", "Book a shipment"),
    );
    content
      .querySelectorAll("button")
      .forEach((b) => (b.dataset.service = index));
  }
  if (target.dataset.open)
    openPanel(target.dataset.open, Number(target.dataset.service || 0));
});
// Reveal once, even when a deep link skips the preceding sections.
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("entered");
        observer.unobserve(entry.target);
      }
    },
    { threshold: 0.06 },
  );
  document
    .querySelectorAll(
      ".strip, .intro, section h2, .map, .stats, .cards, .steps, .feature .pic, .dots, .word",
    )
    .forEach((node) => observer.observe(node));
}
if (location.pathname === "/services") {
  const service = new URLSearchParams(location.search).get("service");
  if (["0", "1", "2", "3"].includes(service))
    document.querySelector('[data-detail="' + service + '"]').click();
  else document.querySelector("#solutions").scrollIntoView();
}
dialog.addEventListener("close", () => {
  if (location.pathname === "/services")
    history.replaceState(null, "", "/#solutions");
});
