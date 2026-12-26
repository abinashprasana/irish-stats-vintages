// The Vintage mark: a V dug down through the ground. Sky fills the cut, gold is the newest layer,
// and the older ones lie under it. Drawn on a 64-unit square.
const SLOPE = 1.46; // how steep the cut is
const TIP = 42; // where the sky ends

// Each layer is as thick on the slope as on the flat, so the folds are parallel.
const lean = Math.hypot(1, SLOPE);
const edges = [
  { y: 15, tip: TIP },
  { y: 22.5, tip: TIP + 7.5 * lean },
  { y: 31, tip: TIP + 16 * lean },
];
export const LAYERS = ["sky", "gold", "tan"].map((name, i) => {
  const { y, tip } = edges[i];
  return { name, y, tip, from: i ? edges[i - 1].y : 0, half: (tip - y) / SLOPE };
});

const n = (v) => +v.toFixed(2);
// The flat part of a layer, tucked a little under the one above.
export const bed = ({ from, y }) => `M0 ${n(from ? from - 1 : 0)}H64V${y}H0Z`;
// The part that dips. Squashed flat about its top edge, it disappears.
export const dip = ({ y, tip, half }) =>
  `M${n(32 - half)} ${y - 1}H${n(32 + half)}V${y}L32 ${n(tip)}L${n(32 - half)} ${y}Z`;
