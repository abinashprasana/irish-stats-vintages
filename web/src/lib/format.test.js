import { describe, expect, test } from "vitest";
import { change, daysRunning, isoDay, periodDate, periodLabel, shortTitle, value } from "./format.js";

describe("periods", () => {
  test("months and quarters start on their first day, in UTC", () => {
    expect(periodDate("2026-09").toISOString()).toBe("2026-09-01T00:00:00.000Z");
    expect(periodDate("2026-Q2").toISOString()).toBe("2026-04-01T00:00:00.000Z");
  });
  test("labels read plainly", () => {
    expect(periodLabel("2026-09")).toBe("Sep 2026");
    expect(periodLabel("2026-Q2")).toBe("Q2 2026");
  });
});

test("a withdrawn value says so instead of showing zero", () => {
  expect(value(null, "%")).toBe("withdrawn");
  expect(value(4.8, "%")).toBe("4.8%");
  expect(value(149714, "Euro Million")).toBe("149,714");
});

test("revisions to percent series are in percentage points", () => {
  expect(change(0.55, "% change on previous quarter")).toBe("+0.55 pp");
  expect(change(-3.623, "%")).toBe("−3.62 pp");
  expect(change(0, "%")).toBe("0 pp");
  expect(value(-1.2, "% change on previous month")).toBe("-1.2%");
});

test("revisions to level series read in their own units", () => {
  expect(change(-528100, "Euro Thousand")).toBe("−€528m");
  expect(change(17421, "Euro Million")).toBe("+€17,421m");
  expect(change(0.7, "Base Year 2021=100")).toBe("+0.7 points");
});

test("days running counts calendar days, including the first", () => {
  const first = "2026-11-29T19:14:44Z";
  expect(daysRunning(first, Date.parse("2026-11-29T23:00:00Z"))).toBe(1);
  expect(daysRunning(first, Date.parse("2026-11-30T00:30:00Z"))).toBe(2);
});

test("the API date is the UTC day", () => {
  expect(isoDay(Date.parse("2026-11-29T23:30:00Z"))).toBe("2026-11-29");
});

test("short titles drop the detail after the first comma", () => {
  expect(shortTitle("Consumer Price Index, all items, base December 2023 = 100")).toBe(
    "Consumer Price Index",
  );
});
