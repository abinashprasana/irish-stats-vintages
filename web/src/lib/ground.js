import { GRAIN, grain } from "./wind.js";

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

// The layer whose surface is nearest to a height, in one column.
export function layerAt(ground, i, y) {
  let best = 0;
  for (let k = 0; k < ground.count; k++) {
    if (Math.abs(ground.heights[k][i] - y) < Math.abs(ground.heights[best][i] - y)) best = k;
  }
  return best;
}

export const RAMP = [
  [96, 104, 50],
  [136, 88, 56],
  [104, 61, 45],
  [68, 41, 34],
  [34, 24, 26],
];

function ramp(age) {
  const at = Math.min(age, 0.9999) * (RAMP.length - 1);
  const i = Math.floor(at);
  return RAMP[i].map((v, c) => v + (RAMP[i + 1][c] - v) * (at - i));
}

// Matted plant fibre, for laying over flat ground.
let fibre;
function matting() {
  if (fibre) return fibre;
  fibre = document.createElement("canvas");
  fibre.width = fibre.height = GRAIN;
  const g = fibre.getContext("2d");
  const pixels = g.createImageData(GRAIN, GRAIN);
  grain.forEach((v, i) => {
    pixels.data[i * 4] = pixels.data[i * 4 + 1] = pixels.data[i * 4 + 2] = v > 127 ? 255 : 0;
    pixels.data[i * 4 + 3] = Math.abs(v - 127) * 0.3;
  });
  g.putImageData(pixels, 0, 0);
  return fibre;
}

export const columnX = (i, count) => -0.47 + (0.94 * i) / Math.max(count - 1, 1);

// The same ground without WebGL. Shown first, and kept where 3D cannot run.
export function drawFlat(canvas, ground, cut, { view = VIEW, top = TOP } = {}) {
  const ratio = Math.min(devicePixelRatio, 2);
  const [w, h] = [canvas.clientWidth, canvas.clientHeight];
  canvas.width = w * ratio;
  canvas.height = h * ratio;
  const g = canvas.getContext("2d");
  g.scale(ratio, ratio);
  const px = h / view;
  const n = ground.periods.length;
  const x = (i) => (columnX(i, n) + 0.5) * w;
  const y = (v) => top * h - v * px;
  const trace = (line, end) => {
    g.moveTo(-2, y(line[0]));
    for (let i = 0; i <= end; i++) g.lineTo(x(i), y(line[i]));
    if (end === n - 1) g.lineTo(w + 2, y(line[end]));
  };
  g.fillStyle = "#1e1517";
  g.beginPath();
  trace(ground.heights.at(-1), n - 1);
  g.lineTo(w, h);
  g.lineTo(0, h);
  g.fill();
  for (let k = ground.count - 1; k >= 0; k--) {
    const end = ground.ends[k];
    const shade = k > cut ? 0.42 : 1;
    const colour = ramp(1 - k / Math.max(ground.count - 1, 1)).map((c) => c * shade);
    g.beginPath();
    trace(ground.heights[k], end);
    g.lineTo(end === n - 1 ? w : x(end), h);
    g.lineTo(0, h);
    g.fillStyle = `rgb(${colour})`;
    g.fill();
    g.beginPath();
    trace(ground.heights[k], end);
    g.strokeStyle = `rgba(255,236,205,${(ground.newYear[k] ? 0.34 : 0.1) * shade})`;
    g.lineWidth = 1;
    g.stroke();
  }
  g.save();
  g.beginPath();
  trace(ground.heights.at(-1), n - 1);
  g.lineTo(w, h);
  g.lineTo(0, h);
  g.clip();
  g.scale(9, 1.6);
  g.fillStyle = g.createPattern(matting(), "repeat");
  g.fillRect(0, 0, w / 9, h / 1.6);
  g.restore();
  // Undug ground: periods no edition had reached.
  g.fillStyle = "#1e1517";
  g.beginPath();
  ground.starts.forEach((k, i) => g.lineTo(x(i), y(ground.heights[k][i])));
  g.lineTo(w, y(ground.heights[ground.starts.at(-1)].at(-1)));
  g.lineTo(w, h);
  g.lineTo(0, h);
  g.fill();
  const k = Math.round(cut);
  g.beginPath();
  trace(ground.heights[k], ground.ends[k]);
  g.strokeStyle = "#f2b51d";
  g.lineWidth = 3;
  g.stroke();
}
