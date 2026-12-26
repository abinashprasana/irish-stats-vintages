import { expect, test } from "vitest";
import { firstReleases, knownAt, mostRevised } from "./known.js";

const at = (d) => `2026-${d}T11:00:00Z`;
const rows = [
  ["2026-01", 1, at("02-01"), "observed"],
  ["2026-01", 9, at("03-01"), "observed"],
  ["2026-02", 5, at("04-01"), "observed"], // came out with March, so March is the new one
  ["2026-03", 7, at("04-01"), "observed"],
  ["2026-02", null, at("05-01"), "observed"],
];
const values = (on) => Object.fromEntries([...knownAt(rows, on)].map(([p, r]) => [p, r[1]]));

test("a day includes everything published on it and nothing later", () => {
  expect(values("2026-01-31")).toEqual({});
  expect(values("2026-02-01")).toEqual({ "2026-01": 1 });
  expect(values("2026-04-01")).toEqual({ "2026-01": 9, "2026-02": 5, "2026-03": 7 });
  expect(values("2026-05-01")["2026-02"]).toBe(null);
});

test("the end of a day counts as that day, with or without fractions of a second", () => {
  const late = [["2026-01", 3, "2026-02-01T23:59:59Z", "source_history"]];
  expect(knownAt(late, "2026-02-01").size).toBe(1);
});

test("only the newest period in a release is a first release", () => {
  expect([...firstReleases(rows)]).toEqual(["2026-01", "2026-03"]);
});

test("the most revised period is one whose first release is on record", () => {
  expect(mostRevised(rows).period).toBe("2026-01");
  expect(mostRevised([rows[0]])).toBe(null);
});
