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
      "<p>Use fictional details only. Requests and handling records are stored locally. Tracking codes reveal a limited status and should only be shared with the intended recipient.</p>",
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
      '<p>Enter a private code issued in the customer portal. Only the latest public milestone is shown.</p><form><label>Tracking code<input name="code" required maxlength="64" autocomplete="off"></label><button class="cta dark">Track shipment →</button><output aria-live="polite"></output></form>',
    );
    const form = content.querySelector("form");
    form.onsubmit = async (e) => {
      e.preventDefault();
      const output = form.querySelector("output");
      output.textContent = "Checking…";
      try {
        const res = await fetch("/api/v1/public/track", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-VaxGuard": "1" },
          body: JSON.stringify({ code: form.elements.code.value.trim() }),
        });
        const item = await res.json();
        output.textContent = item.phase
          ? (item.simulation ? "Simulation · " : "") +
            item.phase +
            " · " +
            new Date(item.at * 1000).toLocaleString()
          : "Tracking information unavailable. Check the code or contact support.";
      } catch {
        output.textContent = "Service unavailable. Try again.";
      }
    };
  } else if (action === "help") {
    show(
      "Customer support",
      '<label>Search help<input type="search" placeholder="Tracking, delay, quote…"></label><details open><summary>Lost your tracking code?</summary><p>Open your shipment in the customer portal. Revoke the old code and issue a new one.</p></details><details><summary>What if a reading is missing?</summary><p>A reporting gap means the temperature is unknown. Ask the handling team for a review.</p></details><details><summary>Delayed shipment or quote changes?</summary><p>Send your reference to the responsible facility. Changes after allocation need staff review.</p></details><a class="cta dark" href="/support">Open a support case →</a>',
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
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observer = new IntersectionObserver(
    (entries) =>
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.animate(
            [
              { opacity: 0, transform: "translateY(24px)" },
              { opacity: 1, transform: "translateY(0)" },
            ],
            { duration: 620, easing: "ease-out" },
          );
          observer.unobserve(entry.target);
        }
      }),
    { threshold: 0.12 },
  );
  document
    .querySelectorAll("section h2,article,.feature,.steps,.stats,.strip")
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
