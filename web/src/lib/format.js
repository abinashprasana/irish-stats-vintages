const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");

export function periodLabel(period) {
  const [year, part] = period.split("-");
  return part.startsWith("Q") ? `${part} ${year}` : `${MONTHS[Number(part) - 1]} ${year}`;
}

export function dayLabel(iso) {
  const d = new Date(iso);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

export function isPercent(unit = "") {
  return unit === "PCCH" || unit.startsWith("%");
}

const plain = (n, digits, least = digits) =>
  Math.abs(n).toLocaleString("en-IE", { minimumFractionDigits: least, maximumFractionDigits: digits });
const minus = (n) => (n < 0 ? "−" : "");

// GDP growth is held to two decimals, and half of its corrections are smaller than one.
const decimals = (unit) => (unit.endsWith("previous quarter") ? 2 : 1);

// How a figure is written on the page, with its unit. `exact` is for setting versions side by
// side, where €17.8 billion twice would hide a change.
export function value(v, unit = "", exact = false) {
  if (v === null || v === undefined) return "withdrawn";
  if (isPercent(unit)) return `${minus(v)}${plain(v, decimals(unit))}%`;
  if (unit.startsWith("Euro")) {
    const millions = unit === "Euro Thousand" ? v / 1000 : v;
    if (exact || Math.abs(millions) < 1000) return `${minus(v)}€${plain(millions, 0)}m`;
    return `${minus(v)}€${plain(millions / 1000, 1)} billion`;
  }
  return `${minus(v)}${plain(v, 1)}`;
}

// How far a figure moved. Percentages move in points, and money in millions.
export function change(v, unit = "") {
  const sign = v > 0 ? "+" : minus(v);
  if (isPercent(unit)) return `${sign}${plain(v, 2, v === 0 ? 0 : decimals(unit))} points`;
  if (unit.startsWith("Euro")) return `${sign}€${plain(unit === "Euro Thousand" ? v / 1000 : v, 0)}m`;
  return `${sign}${plain(v, 1, 0)} points`;
}

// "Consumer Price Index, all items, base ..." to "Consumer Price Index".
export function shortTitle(title) {
  return title.split(",")[0].replace(/ \(.*\)$/, "");
}

// What the numbers are, for a chart's caption.
export function unitLabel(unit) {
  if (!unit) return "";
  if (unit === "PCCH") return "% change on a year earlier";
  if (unit === "%") return "% of the workforce";
  if (unit.startsWith("Euro")) return "euro";
  if (unit.startsWith("Base")) return `index, ${unit.replace(/^Base (Month |Year )?/, "").replace(/ ?= ?/, " = ")}`;
  return unit;
}
