<script>
  // How the archive thinks: every figure has the period it describes and the day it
  // became known. A scrubbed scene builds the grid one step at a time.
  import { onMount } from "svelte";
  import { gsap, reduced, ScrollTrigger } from "../lib/motion.js";
  import { dayLabel } from "../lib/format.js";

  let { firstCapture = null } = $props();

  const periods = ["Jan", "Feb", "Mar"];
  const known = ["5 Jan", "12 Jan", "19 Jan"];
  // Example values only. Row by row: what was known on each day.
  const rows = [
    ["1.0", "", ""],
    ["1.5", "10", ""],
    ["1.0", "12", "20"],
  ];
  const changed = [
    [true, false, false],
    [true, true, false],
    [true, true, true],
  ];

  const steps = [
    "Every figure carries two dates.",
    "First, the period it describes. January's price index is about January.",
    "Second, the day it became known. That is when someone could have used it.",
    "On 5 January the January figure is published: 1.0.",
    "On 12 January it is revised to 1.5, and February arrives. Both versions are kept.",
    "On 19 January it goes back to 1.0. A return is a change too, so it gets its own row.",
    "Read across a row to see what was known that day. Read down a column to see one figure's history.",
  ];

  let scene;
  onMount(() => {
    if (reduced) return;
    const q = gsap.utils.selector(scene);
    const timeline = gsap.timeline({
      defaults: { ease: "power2.out", duration: 1 },
      scrollTrigger: { trigger: scene, start: "top top", end: "bottom bottom", scrub: 0.4 },
    });
    const show = (selector, at) => timeline.fromTo(q(selector), { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, stagger: 0.15 }, at);
    // The old sentence is gone before the new one arrives, so the two never overlap.
    const swap = (from, to, at) => {
      timeline.to(q(`.step-${from}`), { autoAlpha: 0, y: -12, duration: 0.4 }, at);
      timeline.fromTo(q(`.step-${to}`), { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.6 }, at + 0.45);
    };
    show(".step-0", 0);
    for (let i = 1; i < steps.length; i++) swap(i - 1, i, i * 2);
    show(".axis-x, .col", 2.2);
    show(".axis-y, .row-label", 4.2);
    show(".row-0 .cell", 6.2);
    show(".row-1 .cell", 8.2);
    show(".row-2 .cell", 10.2);
    // Light up one row: everything known on 12 January.
    timeline.to(q(".row-1 > span"), { backgroundColor: "#22140f" }, 12.2);
    timeline.to(q(".row-1 .row-label"), { color: "#f0532f" }, 12.2);
    timeline.to({}, { duration: 1.5 });
    return () => {
      timeline.scrollTrigger?.kill();
      timeline.kill();
      ScrollTrigger.refresh();
    };
  });
</script>

<section id="two-clocks" class:still={reduced} bind:this={scene}>
  <div class="stage">
    <div class="words">
      <p class="eyebrow">How it works</p>
      <h2>Two clocks</h2>
      <div class="steps">
        {#each steps as text, i}
          <p class="step step-{i}">{text}</p>
        {/each}
      </div>
    </div>

    <figure class="grid-wrap">
      <span class="example">Example, not real data</span>
      <div class="grid" role="table" aria-label="Example: values known on each day">
        <div role="row" class="head">
          <span class="corner axis-y" role="columnheader">Known on ↓ / Period →</span>
          {#each periods as p}<span class="col axis-x" role="columnheader">{p}</span>{/each}
        </div>
        {#each rows as row, r}
          <div role="row" class="row row-{r}">
            <span class="row-label" role="rowheader">{known[r]}</span>
            {#each row as cell, c}
              <span class="cell num" class:fresh={cell && changed[r][c]} role="cell">{cell || "·"}</span>
            {/each}
          </div>
        {/each}
      </div>
      <figcaption>
        {#if firstCapture}
          In the real archive, the OECD series bring every edition back to 2015. Five CSO tables
          have older copies saved by the Internet Archive, back to 2020. Daily capture of the CSO
          and ECB began on {dayLabel(firstCapture)}, and adds a row each time a source changes a
          figure.
        {/if}
      </figcaption>
    </figure>
  </div>
</section>

<style>
  section {
    height: 520vh;
    padding: 0;
  }
  .stage {
    position: sticky;
    top: 0;
    height: 100svh;
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr);
    gap: clamp(32px, 6vw, 96px);
    align-items: center;
    padding: 0 var(--gutter);
  }
  .words {
    display: grid;
    gap: 16px;
  }
  h2 {
    font-size: clamp(40px, 5.6vw, 84px);
  }
  .steps {
    position: relative;
    min-height: 8em;
  }
  .step {
    position: absolute;
    inset: 0 auto auto 0;
    font-size: clamp(19px, 1.7vw, 24px);
    max-width: 30ch;
    color: var(--bone);
    visibility: hidden;
  }
  .grid-wrap {
    margin: 0;
    position: relative;
    display: grid;
    gap: 16px;
  }
  .example {
    justify-self: start;
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 4px 8px;
    border: 1px solid var(--safelight);
    color: var(--safelight);
  }
  /* Each cell draws its own lines, so the grid builds as its cells appear. */
  .head,
  .row {
    display: grid;
    grid-template-columns: 1.3fr repeat(3, 1fr);
  }
  .head > span,
  .row > span {
    border: 1px solid var(--line);
    margin: 0 -1px -1px 0;
    padding: clamp(10px, 1.6vw, 20px);
  }
  .corner,
  .col,
  .row-label {
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
  }
  .cell {
    font-size: clamp(18px, 2vw, 28px);
    color: var(--bone-dim);
  }
  .cell.fresh {
    color: var(--safelight);
  }
  .still .row-1 > span {
    background: #22140f;
  }
  .still .row-1 .row-label {
    color: var(--safelight);
  }
  figcaption {
    color: var(--muted);
    font-size: 14px;
    max-width: 52ch;
  }

  /* Reduced motion: no pinning, every step in a list, the finished grid. */
  .still {
    height: auto;
    padding: clamp(72px, 12vh, 140px) 0;
  }
  .still .stage {
    position: static;
    height: auto;
  }
  .still .steps {
    display: grid;
    gap: 12px;
    min-height: 0;
  }
  .still .step {
    position: static;
    visibility: visible;
    font-size: 18px;
  }

  @media (max-width: 900px) {
    .stage {
      grid-template-columns: 1fr;
      align-content: center;
      gap: 24px;
    }
    .steps {
      min-height: 6.5em;
    }
  }
</style>
