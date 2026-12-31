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
const sample =
  "<p>Training shipment VG-001 · Illustrative timeline</p><ol><li>Packed at origin</li><li>Dispatched to destination</li><li>Handling review in progress</li></ol><p>This sample does not retrieve private operational data.</p>";
function openPanel(action, service = 0) {
  if (action === "track") {
    show(
      "Track your shipment",
      '<p>Try the sample code VG-001. This preview uses fictional shipment data.</p><form><label>Tracking code<input required maxlength="60" placeholder="VG-001"></label><button class="cta dark">Track shipment →</button><output aria-live="polite"></output></form>',
    );
    content.querySelector("form").onsubmit = (e) => {
      e.preventDefault();
      content.querySelector("output").innerHTML =
        content.querySelector("input").value.trim().toUpperCase() === "VG-001"
          ? sample
          : "No sample shipment found. Check the demo code.";
    };
  } else if (action === "quote" || action === "book") {
    const kind = action === "quote" ? "Request a quote" : "Book a shipment";
    show(
      kind,
      '<p>Preview only. Save a draft in this tab using fictional details. Nothing is sent or booked.</p><form><label>Service<select name="service">' +
        services
          .map(
            (s, i) =>
              "<option " +
              (i === service ? "selected" : "") +
              ">" +
              s +
              "</option>",
          )
          .join("") +
        '</select></label><label>From<input name="origin" required maxlength="52" placeholder="East"></label><label>To<input name="destination" required maxlength="52" placeholder="West"></label><label>Packages<input type="number" min="1" max="10000" name="packages" required value="1"></label><button class="cta dark">Save preview draft →</button><output></output></form>',
    );
    content.querySelector("form").onsubmit = (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      if (
        data.origin.trim().toLowerCase() ===
          data.destination.trim().toLowerCase() ||
        !data.origin.trim() ||
        !data.destination.trim()
      ) {
        content.querySelector("output").textContent =
          "Enter two different locations.";
        return;
      }
      sessionStorage.setItem("vgPreview:" + action, JSON.stringify(data));
      show(
        "Draft saved",
        "<p>Saved in this tab only. No shipment or quote has been submitted.</p>" +
          button("customer", "View drafts"),
      );
    };
  } else if (action === "customer") {
    show(
      "Customer portal preview",
      '<p>Local drafts only. This preview has no customer account or live orders.</p><div id="drafts"></div>' +
        button("track", "Track sample shipment"),
    );
    for (const kind of ["quote", "book"]) {
      const saved = sessionStorage.getItem("vgPreview:" + kind);
      if (!saved) continue;
      const d = JSON.parse(saved),
        p = document.createElement("p");
      p.textContent =
        (kind === "book" ? "Booking" : "Quote") +
        " · " +
        d.service +
        " · " +
        d.origin +
        " → " +
        d.destination +
        " · Packages: " +
        d.packages;
      document.querySelector("#drafts").append(p);
    }
  } else if (action === "help") {
    show(
      "Customer support",
      "<details open><summary>How do I track a shipment?</summary><p>Use VG-001 in the sample tracker. Live customer tracking is outside this preview.</p></details><details><summary>What does a handling review mean?</summary><p>Staff are checking the shipment record. Receipt alone does not release a hold.</p></details><details><summary>Where are my drafts?</summary><p>Open Customer portal in this tab. Closing the tab clears the drafts.</p></details>" +
        button("customer", "View customer preview"),
    );
  }
}
document.addEventListener("click", (e) => {
  const target = e.target.closest("button");
  if (e.target === dialog || target?.classList.contains("close"))
    dialog.close();
  if (!target) return;
  if (target.dataset.detail !== undefined) {
    const index = Number(target.dataset.detail);
    show(
      services[index],
      "<p>" + details[index] + "</p>" + button("quote", "Request a quote"),
    );
    content.querySelector("button").dataset.service = index;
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
