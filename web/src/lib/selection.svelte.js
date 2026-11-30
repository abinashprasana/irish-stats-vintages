import { reduced } from "./motion.js";

// Which series the time machine shows. Other sections can set it to send a reader there.
export const selection = $state({ series: null });

export function open(seriesId) {
  selection.series = seriesId;
  document
    .getElementById("time-machine")
    ?.scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
}
