// What was known, worked out from a series' own history. The API answers the same questions, and
// tests/test_site.py checks that the two agree.
// A row is [period, value, published_at, origin].

export const day = (row) => row[2].slice(0, 10);

// The last value published for each period by the end of a day. A null value was withdrawn.
export function knownAt(rows, on) {
  const known = new Map();
  for (const row of rows) {
    if (day(row) > on) continue;
    const held = known.get(row[0]);
    if (!held || held[2] <= row[2]) known.set(row[0], row);
  }
  return known;
}

export function versions(rows) {
  const all = Map.groupBy(rows, (row) => row[0]);
  for (const list of all.values()) list.sort((a, b) => (a[2] < b[2] ? -1 : 1));
  return all;
}

// A period's first value is its first release only if it was the newest period in that release.
// Anything older may have been published before, in a release the archive has no copy of.
export function firstReleases(rows) {
  const newest = new Map();
  for (const [period, , published] of rows) {
    if (!(newest.get(published) >= period)) newest.set(published, period);
  }
  return new Set(
    [...versions(rows).values()].map(([first]) => first).filter((r) => newest.get(r[2]) === r[0]).map((r) => r[0]),
  );
}

// The period whose first release is furthest from its latest value.
export function mostRevised(rows) {
  const seen = firstReleases(rows);
  let best = null;
  for (const [period, list] of versions(rows)) {
    const [first, last] = [list[0][1], list.at(-1)[1]];
    if (!seen.has(period) || list.length < 2 || first === null || last === null) continue;
    const moved = Math.abs(last - first);
    if (!best || moved > best.moved) best = { period, list, moved };
  }
  return best;
}
