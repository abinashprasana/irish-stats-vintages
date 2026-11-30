// "2026-09" and "2026-Q2" to the first day of that period, in UTC.
export function periodDate(period) {
  const [year, part] = period.split("-");
  const month = part.startsWith("Q") ? (Number(part.slice(1)) - 1) * 3 : Number(part) - 1;
  return new Date(Date.UTC(Number(year), month, 1));
}

const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");

export function periodLabel(period) {
  const [year, part] = period.split("-");
  return part.startsWith("Q") ? `${part} ${year}` : `${MONTHS[Number(part) - 1]} ${year}`;
}

export function dayLabel(iso) {
  const d = new Date(iso);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

// Calendar days the archive has run, counting the first day: started yesterday means 2.
export function daysRunning(firstCapture, now = Date.now()) {
  const day = (t) => Math.floor(new Date(t).getTime() / 86_400_000);
  return day(now) - day(firstCapture) + 1;
}

// The YYYY-MM-DD the API takes, for a moment in UTC.
export function isoDay(moment) {
  return new Date(moment).toISOString().slice(0, 10);
}

export function value(v, unit = "") {
  if (v === null || v === undefined) return "withdrawn";
  const digits = Math.abs(v) >= 1000 ? 0 : 1;
  const text = v.toLocaleString("en-IE", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
  return isPercent(unit) ? `${text}%` : text;
}

export function isPercent(unit = "") {
  return unit === "PCCH" || unit.startsWith("%");
}

// A revision: the latest value minus the first, in words that fit the unit. Percent series move
// in percentage points, index series in points, euro series in millions.
export function change(v, unit = "") {
  const sign = v > 0 ? "+" : v < 0 ? "−" : "";
  const size = Math.abs(v);
  const say = (n, digits) => n.toLocaleString("en-IE", { maximumFractionDigits: digits });
  if (isPercent(unit)) return `${sign}${say(size, 2)} pp`;
  if (unit === "Euro Thousand") return `${sign}€${say(size / 1000, 0)}m`;
  if (unit === "Euro Million") return `${sign}€${say(size, 0)}m`;
  if (unit.startsWith("Base")) return `${sign}${say(size, 1)} points`;
  return `${sign}${say(size, 2)}`;
}

// "Consumer Price Index, all items, base ..." to "Consumer Price Index".
export function shortTitle(title) {
  return title.split(",")[0].replace(/ \(.*\)$/, "");
}

// Unit labels as the sources write them, made readable.
export function unitLabel(unit) {
  if (unit === "PCCH") return "annual % change";
  if (unit === "%") return "percent";
  return unit ?? "";
}
