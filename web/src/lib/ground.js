import { veil } from "./peat.js";

// A series as ground. Each edition is a layer, oldest at the bottom, and its line is the series as
// that edition showed it. Older layers stop short because later periods did not exist yet.

const DEEP = 7; // world units from the newest layer to the oldest
export const VIEW = 12; // world units the canvas shows from top to bottom
export const TOP = 0.32; // how far down the canvas the newest layer sits
const RELIEF = 1.25; // height of the largest swing in the series

// rows: [period, value, published_at, origin], in the order the archive writes them.
export function shape(rows) {
  const periods = [...new Set(rows.map((r) => r[0]))].sort();
  const column = new Map(periods.map((p, i) => [p, i]));
  const byDay = Map.groupBy(rows, (r) => r[2].slice(0, 10));
  const days = [...byDay.keys()].sort();

  const layers = [];
  let current = new Array(periods.length).fill(undefined);
  for (const day of days) {
    current = current.slice();
    // Two releases can share a day, so apply them in the order they came out.
    for (const [period, value] of byDay.get(day).sort((a, b) => (a[2] < b[2] ? -1 : 1))) {
      current[column.get(period)] = value;
    }
    layers.push(current);
  }

  const seen = rows.map((r) => r[1]).filter((v) => v !== null);
  const low = Math.min(...seen);
  const span = Math.max(...seen) - low || 1;
  const step = DEEP / Math.max(layers.length - 1, 1);
  const count = layers.length;
  // Heights with every column filled, so the ground reaches both edges. `ends` says which are real.
  const ends = layers.map((l) => l.findLastIndex((v) => v !== undefined && v !== null));
  const starts = periods.map((_, i) => layers.findIndex((l) => l[i] !== undefined && l[i] !== null));
  const heights = [];
  layers.forEach((layer, k) => {
    const base = -DEEP + k * step;
    const line = new Float32Array(periods.length);
    let last = layer.find((v) => v !== undefined && v !== null) ?? low;
    for (let i = 0; i < line.length; i++) {
      if (layer[i] !== undefined && layer[i] !== null) last = layer[i];
      line[i] = base + ((last - low) / span) * RELIEF - RELIEF / 2;
      // A figure revised down would cut into the layer below. Ground cannot, so it rests on it.
      if (k) line[i] = Math.max(line[i], heights[k - 1][i] + step * 0.12);
    }
    heights.push(line);
  });
  const newYear = days.map((d, k) => k === 0 || d.slice(0, 4) !== days[k - 1].slice(0, 4));
  return { periods, days, layers, heights, ends, starts, step, count, newYear };
}

// Height of the ground at a depth between two layers.
export function surface(ground, cut, i) {
  const k = Math.min(Math.floor(cut), ground.count - 1);
  const next = Math.min(k + 1, ground.count - 1);
  return ground.heights[k][i] + (ground.heights[next][i] - ground.heights[k][i]) * (cut - k);
}

// How deep a height is in one column, as a layer number with a fraction.
export function depthAt(ground, i, y) {
  const top = ground.count - 1;
  if (y >= ground.heights[top][i]) return top;
  for (let k = top; k > 0; k--) {
    const [high, low] = [ground.heights[k][i], ground.heights[k - 1][i]];
    if (y >= low) return k - 1 + (y - low) / (high - low);
  }
  return 0;
}

// Points to draw between one period and the next. The curve goes through every real figure and
// never past one, so a peak stays where it is. (Fritsch and Carlson's monotone cubic.)
function curve(line, parts) {
  const n = line.length;
  const out = new Float32Array((n - 1) * parts + 1);
  const rise = (i) => line[i + 1] - line[i];
  const slope = (i) => {
    if (i === 0 || i === n - 1) return 0;
    const [a, b] = [rise(i - 1), rise(i)];
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  };
  for (let i = 0; i < n - 1; i++) {
    const [m, k] = [slope(i), slope(i + 1)];
    for (let j = 0; j < parts; j++) {
      const t = j / parts;
      const u = 1 - t;
      out[i * parts + j] =
        line[i] * u * u * (1 + 2 * t) + m * t * u * u + line[i + 1] * t * t * (3 - 2 * t) - k * t * t * u;
    }
  }
  out[out.length - 1] = line[n - 1];
  return out;
}

// The ground as it is drawn. `undug` is the edge of what no edition had reached.
const drawn = new WeakMap();
export function refine(ground) {
  if (drawn.has(ground)) return drawn.get(ground);
  const parts = ground.periods.length < 12 ? 12 : 4;
  const heights = [];
  for (const line of ground.heights) {
    const fine = curve(line, parts);
    const under = heights.at(-1);
    if (under) fine.forEach((h, i) => h < under[i] && (fine[i] = under[i]));
    heights.push(fine);
  }
  const undug = curve(ground.starts.map((k, i) => ground.heights[k][i]), parts);
  const found = { parts, heights, undug, columns: undug.length };
  drawn.set(ground, found);
  return found;
}

// Living moss, the tan of young peat, then darker as it rots. [how deep, colour]
export const RAMP = [
  [0, [92, 108, 46]],
  [0.05, [120, 108, 56]],
  [0.13, [160, 113, 70]],
  [0.42, [128, 80, 51]],
  [0.74, [88, 54, 40]],
  [1, [56, 37, 33]],
];
export function ramp(age) {
  const k = Math.max(RAMP.findIndex(([at]) => at >= age), 1);
  const [[a, from], [b, to]] = [RAMP[k - 1], RAMP[k]];
  return from.map((v, c) => v + (to[c] - v) * Math.min(Math.max((age - a) / (b - a), 0), 1));
}
// No two editions laid down quite the same peat.
export const tint = (k) => 0.94 + 0.12 * ((k * 0.618034) % 1);

// Where a column falls across the screen, from -0.5 to 0.5.
export const columnX = (i, count) => -0.47 + (0.94 * i) / Math.max(count - 1, 1);

// The same ground without WebGL. Shown first, and kept where 3D cannot run.
export function drawFlat(canvas, ground, cut, { view = VIEW, top = TOP } = {}) {
  const ratio = Math.min(devicePixelRatio, 2);
  const [w, h] = [canvas.clientWidth, canvas.clientHeight];
  canvas.width = w * ratio;
  canvas.height = h * ratio;
  const g = canvas.getContext("2d");
  g.scale(ratio, ratio);
  const { heights, undug, parts, columns } = refine(ground);
  const x = (i) => (columnX(i, columns) + 0.5) * w;
  const y = (v) => top * h - (v * h) / view;
  const trace = (line, end) => {
    g.beginPath();
    g.moveTo(-2, y(line[0]));
    for (let i = 0; i <= end; i++) g.lineTo(x(i), y(line[i]));
    if (end === columns - 1) g.lineTo(w + 2, y(line[end]));
  };
  const fill = (colour, end = columns - 1) => {
    g.lineTo(end === columns - 1 ? w + 2 : x(end), h);
    g.lineTo(-2, h);
    g.fillStyle = colour;
    g.fill();
  };
  g.lineJoin = "round";
  for (let k = ground.count - 1; k >= 0; k--) {
    // One period past the last known one. The undug ground is drawn over it, with a clean edge.
    const end = Math.min((ground.ends[k] + 1) * parts, columns - 1);
    const shade = (k > cut ? 0.6 : 1) * tint(k);
    const age = (j) => `rgb(${ramp(1 - j / Math.max(ground.count - 1, 1)).map((c) => c * shade)})`;
    trace(heights[k], end);
    if (ground.count > 14) fill(age(k), end);
    else {
      // Few releases make thick layers, and a thick layer changes on the way down.
      const [from, to] = [y(heights[k][0]), y(k ? heights[k - 1][0] : heights[0][0] - ground.step)];
      const down = g.createLinearGradient(0, from, 0, to);
      for (let j = 0; j <= 8; j++) down.addColorStop(j / 8, age(Math.max(k - j / 8, 0)));
      fill(down, end);
    }
  }
  const mat = (strength) => {
    const fibres = veil(strength);
    if (!fibres) return;
    g.save();
    g.clip();
    g.scale(1 / ratio, 1 / ratio); // one point of fibre to one point of screen
    g.fillStyle = g.createPattern(fibres, "repeat");
    g.fillRect(0, 0, w * ratio, h * ratio);
    g.restore();
  };
  trace(heights.at(-1), columns - 1);
  fill("transparent");
  mat(0.85);
  ground.newYear.forEach((first, k) => {
    if (!first) return;
    trace(heights[k], Math.min((ground.ends[k] + 1) * parts, columns - 1));
    g.strokeStyle = `rgba(255,232,200,${k > cut ? 0.16 : 0.34})`;
    g.lineWidth = 1;
    g.stroke();
  });
  trace(undug, columns - 1);
  fill("#1e1517");
  mat(0.2);
  const k = Math.round(cut);
  trace(heights[k], ground.ends[k] * parts);
  g.strokeStyle = "#f2b51d";
  g.lineWidth = 3;
  g.lineCap = "round";
  g.stroke();
}
