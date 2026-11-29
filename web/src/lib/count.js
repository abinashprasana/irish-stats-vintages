import { gsap, reduced } from "./motion.js";

// Svelte action: a number that counts up the first time it scrolls into view,
// and moves to any new value after that.
export function count(node, target) {
  const show = (n) => (node.textContent = Math.round(n).toLocaleString("en-IE"));
  const tally = { n: 0 };
  let seen = reduced;
  const run = () => gsap.to(tally, { n: target, duration: 1.6, ease: "power3.out", onUpdate: () => show(tally.n) });

  show(reduced ? target : 0);
  const watcher = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting || seen) return;
    seen = true;
    watcher.disconnect();
    run();
  });
  if (!reduced) watcher.observe(node);

  return {
    update(next) {
      target = next;
      if (reduced) show(target);
      else if (seen) run();
    },
    destroy: () => watcher.disconnect(),
  };
}
