// One wind for the whole scene, so a gust that ruffles the pools bends the plants a moment later.
//
// The numbers come from filmed crops about 70 cm tall (Py, de Langre and Moulia, 2006, Journal of
// Fluid Mechanics 568): waves crossed them at 3.1 m/s, 1.4 m from crest to crest, and a plant
// let go swung about once a second and settled within a few.

export const SPEED = 3.1;
export const ACROSS = 13; // metres of bog from one side of the screen to the other, at the front

// Random heights, made once and shared by every shader as a picture. Working them out again for
// each pixel cost more than everything else on the page.
export const GRAIN = 256;
export const grain = (() => {
  const table = new Uint8Array(GRAIN * GRAIN);
  let s = 20261129; // the first day of capture
  for (let i = 0; i < table.length; i++) {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    table[i] = s >>> 24;
  }
  return table;
})();

// The same field in GLSL and in JavaScript. Keep them in step.
export const NOISE = /* glsl */ `
  uniform sampler2D uGrain;
  float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    return texture2D(uGrain, (i + f * f * (3.0 - 2.0 * f) + 0.5) / ${GRAIN.toFixed(1)}).r;
  }`;
export const GUST = /* glsl */ `
  // at: metres across and metres away. Lulls and gusts, carried from left to right.
  float gust(vec2 at, float t) {
    float x = at.x - t * ${SPEED.toFixed(1)};
    float lull = noise(vec2(x / 16.0, at.y / 14.0 + t * 0.03));
    float puff = noise(vec2(x / 4.5, at.y / 5.0 + 40.0));
    return smoothstep(0.32, 0.9, lull * 0.65 + puff * 0.35);
  }`;

const at = (x, y) => grain[(y & (GRAIN - 1)) * GRAIN + (x & (GRAIN - 1))] / 255;
function noise(x, y) {
  const [i, j] = [Math.floor(x), Math.floor(y)];
  const ease = (f) => f * f * (3 - 2 * f);
  const [u, v] = [ease(x - i), ease(y - j)];
  const low = at(i, j) * (1 - u) + at(i + 1, j) * u;
  return low * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v;
}
export function gust(across, away, t) {
  const x = across - t * SPEED;
  const n = noise(x / 16, away / 14 + t * 0.03) * 0.65 + noise(x / 4.5, away / 5 + 40) * 0.35;
  const s = Math.min(Math.max((n - 0.32) / 0.58, 0), 1);
  return s * s * (3 - 2 * s);
}

// A plant is a spring that has been pushed. It leans, swings past, and settles.
export function sway(plant, push, dt) {
  const w = 2 * Math.PI * plant.swing; // swings a second
  // Small steps, or a slow frame would make the spring gain energy.
  for (let left = dt; left > 0; left -= 0.01) {
    const step = Math.min(left, 0.01);
    plant.speed += (w * w * (push * plant.give - plant.bend) - 2 * plant.drag * w * plant.speed) * step;
    plant.bend += plant.speed * step;
  }
}
