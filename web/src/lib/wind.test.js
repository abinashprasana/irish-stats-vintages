import { expect, test } from "vitest";
import { gust, SPEED, sway } from "./wind.js";

test("a gust is carried along at the speed of the wind", () => {
  // Close enough in time that the slow change of the lulls does not matter.
  expect(gust(5 + SPEED * 0.1, 2, 10.1)).toBeCloseTo(gust(5, 2, 10), 1);
  const all = Array.from({ length: 400 }, (_, i) => gust(i, 0, 0));
  expect(Math.min(...all)).toBe(0); // there are real lulls
  expect(Math.max(...all)).toBeGreaterThan(0.6); // and real gusts
});

test("a pushed plant overshoots, then settles where the wind holds it", () => {
  const plant = { swing: 1.05, drag: 0.12, give: 0.4, bend: 0, speed: 0 };
  let most = 0;
  for (let i = 0; i < 60 * 8; i++) {
    sway(plant, 1, 1 / 60);
    most = Math.max(most, plant.bend);
  }
  expect(most).toBeGreaterThan(0.5);
  expect(plant.bend).toBeCloseTo(0.4, 2);
});

test("a long pause between frames does not throw a plant about", () => {
  const plant = { swing: 2.4, drag: 0.1, give: 0.4, bend: 0, speed: 0 };
  sway(plant, 1, 2);
  expect(Math.abs(plant.bend)).toBeLessThan(0.9);
});
