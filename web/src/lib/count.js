import { gsap, reduced } from "./motion.js";

// Svelte action: a value that moves from one number to another the first time it is seen.
// Used to show a first published figure turning into today's.
export function morph(node, params) {
  let { from, to, format } = params;
  const tally = { v: from };
  const show = (v) => (node.textContent = format(v));
  let seen = false;
  const run = () => {
    tally.v = from;
    gsap.to(tally, { v: to, duration: 2.2, delay: 0.3, ease: "power2.inOut", onUpdate: () => show(tally.v) });
  };
  show(reduced ? to : from);
  const watcher = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting || seen || reduced) return;
    seen = true;
    run();
  });
  watcher.observe(node);
  return {
    update(next) {
      ({ from, to, format } = next);
      gsap.killTweensOf(tally);
      if (reduced) show(to);
      else if (seen) run();
      else show(from);
    },
    destroy: () => {
      watcher.disconnect();
      gsap.killTweensOf(tally);
    },
  };
}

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
