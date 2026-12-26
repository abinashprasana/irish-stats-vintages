import { expect, test } from "vitest";
import { change, periodLabel, shortTitle, unitLabel, value } from "./format.js";

test("period labels read plainly", () => {
  expect(periodLabel("2026-09")).toBe("Sep 2026");
  expect(periodLabel("2026-Q2")).toBe("Q2 2026");
});

test("a withdrawn value says so instead of showing zero", () => {
  expect(value(null, "%")).toBe("withdrawn");
  expect(value(-1.2, "% change on previous month")).toBe("−1.2%");
});

test("GDP growth keeps two decimals, so a small correction can be seen", () => {
  expect(value(10.78, "% change on previous quarter")).toBe("10.78%");
  expect(value(10.8, "% change on previous quarter")).toBe("10.80%");
  expect(value(7.7, "%")).toBe("7.7%");
});

test("money is written as money, whatever the source counts in", () => {
  expect(value(17776700, "Euro Thousand")).toBe("€17.8 billion");
  expect(value(17776700, "Euro Thousand", true)).toBe("€17,777m");
  expect(value(159433, "Euro Million")).toBe("€159.4 billion");
  expect(value(812, "Euro Million")).toBe("€812m");
});

test("a move is given in the unit it moved in", () => {
  expect(change(0.55, "% change on previous quarter")).toBe("+0.55 points");
  expect(change(-3.623, "%")).toBe("−3.62 points");
  expect(change(0, "%")).toBe("0 points");
  expect(change(-528100, "Euro Thousand")).toBe("−€528m");
  expect(change(0.7, "Base Year 2021=100")).toBe("+0.7 points");
});

test("units read as words", () => {
  expect(unitLabel("Base Year 2021=100")).toBe("index, 2021 = 100");
  expect(unitLabel("Base Month December 2023 = 100")).toBe("index, December 2023 = 100");
});

test("short titles drop the detail after the first comma", () => {
  expect(shortTitle("Consumer Price Index, all items, base December 2023 = 100")).toBe(
    "Consumer Price Index",
  );
});
