import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

// The visitor's setting, or ?motion=reduced to test the same path.
export const reduced =
  typeof window !== "undefined" &&
  (window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
    new URLSearchParams(window.location.search).get("motion") === "reduced");

if (reduced && typeof document !== "undefined") {
  document.documentElement.classList.add("reduce-motion");
}

export { gsap, ScrollTrigger };
