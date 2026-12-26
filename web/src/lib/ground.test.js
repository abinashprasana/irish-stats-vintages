import { expect, test } from "vitest";
import { depthAt, refine, shape, surface } from "./ground.js";

const rows = [
  ["2026-01", 5, "2026-02-01T11:00:00Z", "observed"],
  ["2026-01", 4, "2026-03-01T11:00:00Z", "observed"],
  ["2026-02", 6, "2026-03-01T11:00:00Z", "observed"],
  ["2026-02", null, "2026-04-01T11:00:00Z", "observed"],
];

test("each release day is a layer holding what was known by then", () => {
  const ground = shape(rows);
  expect(ground.days).toEqual(["2026-02-01", "2026-03-01", "2026-04-01"]);
  expect(ground.layers).toEqual([
    [5, undefined],
    [4, 6],
    [4, null],
  ]);
  expect(ground.ends).toEqual([0, 1, 0]); // the withdrawn February is not ground any more
  expect(ground.starts).toEqual([0, 1]);
});

test("a layer never cuts into the one below, whatever was revised", () => {
  const ground = shape(rows);
  for (let k = 1; k < ground.count; k++) {
    ground.heights[k].forEach((h, i) => expect(h).toBeGreaterThan(ground.heights[k - 1][i]));
  }
});

test("a height gives back the depth it came from, between layers too", () => {
  const ground = shape(rows);
  for (const cut of [0, 0.4, 1, 1.75, 2]) {
    expect(depthAt(ground, 0, surface(ground, cut, 0))).toBeCloseTo(cut, 5);
  }
  expect(depthAt(ground, 0, 99)).toBe(2);
  expect(depthAt(ground, 0, -99)).toBe(0);
});

test("the drawn curve passes through every figure and never beyond one", () => {
  const values = [3, 3, 9, 4, 4.5, 12, 1];
  const ground = shape(values.map((v, i) => [`2026-0${i + 1}`, v, "2026-09-01T11:00:00Z", "observed"]));
  const { heights, parts } = refine(ground);
  const [real, fine] = [ground.heights[0], heights[0]];
  real.forEach((h, i) => expect(fine[i * parts]).toBeCloseTo(h, 5));
  fine.forEach((h, j) => {
    const i = Math.min(Math.floor(j / parts), real.length - 2);
    expect(h).toBeGreaterThanOrEqual(Math.min(real[i], real[i + 1]) - 1e-5);
    expect(h).toBeLessThanOrEqual(Math.max(real[i], real[i + 1]) + 1e-5);
  });
});
