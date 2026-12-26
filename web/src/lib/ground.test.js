import { expect, test } from "vitest";
import { layerAt, shape, surface } from "./ground.js";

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

test("pointing at a layer's surface finds that layer", () => {
  const ground = shape(rows);
  for (let k = 0; k < ground.count; k++) {
    expect(layerAt(ground, 0, surface(ground, k, 0))).toBe(k);
  }
});
