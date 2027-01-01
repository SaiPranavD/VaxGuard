const titles: Record<string, string> = {
  FM: "Manager",
  TO: "Driver",
  CO: "Storage officer",
  QC: "Quality officer",
  MT: "Technician",
};
export function displayName(value: string) {
  if (typeof window === "undefined" || location.port !== "8010") return value;
  const match =
    /^(FM|TO|CO|QC|MT)(East|West|Regional|Depot|District|Factory)$/.exec(value);
  return match ? titles[match[1]] + " · " + match[2] : value;
}
