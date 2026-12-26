<script>
  // The first screen. The ground is every edition of one series, and the corer reads it: across
  // for the month, down for the date.
  import { onMount } from "svelte";
  import { read } from "../lib/data.js";
  import { dayLabel, periodLabel, value } from "../lib/format.js";
  import { depthAt, drawFlat, shape } from "../lib/ground.js";
  import { air } from "../lib/air.svelte.js";
  import { createBackdrop, createBirds } from "../lib/backdrop.js";
  import { reduced } from "../lib/motion.js";
  import { peat } from "../lib/peat.js";
  import Slider from "../lib/Slider.svelte";

  const SERIES = "oecd_unemployment_rate";
  const UNIT = "%";
  // Revised further than any other month whose first release is on record.
  const START = "2021-03";

  let ground = $state.raw(null);
  let failed = $state(false);
  let layer = $state(0);
  let month = $state(0);
  let view = $state.raw(null);
  let deep = $state(false); // true once the 3D ground is drawn
  let dug = $state(false);
  let flat, canvas, field, art, moving, sky;
  let card = $state();
  let alive = $state(false);
  let backdrop = $state.raw(null);
  let scene;

  const newest = $derived(ground ? ground.count - 1 : 0);
  const period = $derived(ground?.periods[month]);
  const day = $derived(ground?.days[layer]);
  const known = $derived(ground?.layers[layer][month]);
  const latest = $derived(ground?.layers[newest][month]);
  const past = $derived(ground?.periods[ground.ends[layer]]);
  // Says what the dark ground is, wherever there is room beside the end of the line.
  const beyond = $derived.by(() => {
    if (!view?.end || !card) return false;
    const { x, y } = view.end;
    if (x + 190 > field.clientWidth) return false;
    return !(x + 190 > card.offsetLeft && y + 50 > card.offsetTop && y < card.offsetTop + card.offsetHeight);
  });
  const first = $derived(ground?.layers[ground.starts[month]][month]);

  async function load() {
    failed = false;
    try {
      const found = shape(await read(SERIES));
      month = Math.max(found.periods.indexOf(START), 0);
      layer = found.count - 1;
      ground = found;
    } catch {
      failed = true;
    }
  }

  onMount(() => {
    load();
    createBackdrop(moving, art, `${import.meta.env.BASE_URL}art/bog-map.webp`, () => (alive = true))
      .then((made) => (backdrop = made))
      .catch((error) => console.warn("The painting stays still.", error));
    return () => {
      scene?.destroy();
      backdrop?.destroy();
    };
  });

  // The flat ground is drawn at once. The 3D one is fetched after it and fades in over it.
  $effect(() => {
    if (!ground || scene) return;
    peat.then(() => scene || drawFlat(flat, ground, layer));
    const start = async () => {
      try {
        const [{ createScene }, fibres] = await Promise.all([import("../lib/scene.js"), peat]);
        scene = createScene(canvas, ground, {
          base: import.meta.env.BASE_URL,
          still: reduced,
          fibres,
          onframe: (next) => {
            view = next;
            deep = true;
          },
        });
        scene.calm(air.still);
        scene.set(layer, month);
      } catch (error) {
        console.warn("3D is not available, keeping the flat ground.", error);
      }
    };
    (window.requestIdleCallback ?? setTimeout)(start);
  });

  $effect(() => {
    const [k, i] = [layer, month];
    if (!ground) return;
    if (scene) held || scene.set(k, i);
    else drawFlat(flat, ground, k);
  });

  $effect(() => {
    const { still } = air; // read first, or a scene that loads later would never hear of a change
    scene?.calm(still);
  });

  // The painting moves only while it is on screen and movement is wanted.
  $effect(() => {
    if (!backdrop || air.still) return;
    const birds = createBirds(sky);
    let frame;
    let odd = false;
    const step = (time) => {
      frame = requestAnimationFrame(step);
      odd = !odd;
      if (odd) return;
      backdrop.draw(time / 1000);
      birds.draw(time / 1000);
    };
    const watch = new IntersectionObserver(([entry]) => {
      cancelAnimationFrame(frame);
      if (entry.isIntersecting) frame = requestAnimationFrame(step);
    });
    watch.observe(moving);
    return () => {
      cancelAnimationFrame(frame);
      watch.disconnect();
    };
  });

  let held = null;
  function grab(event) {
    const box = field.getBoundingClientRect();
    held = { x: event.clientX - box.left - view.ledge.x, y: event.clientY - box.top - view.ledge.y };
    event.currentTarget.setPointerCapture(event.pointerId);
  }
  function drag(event) {
    if (!held) return;
    const box = field.getBoundingClientRect();
    const share = ((event.clientX - box.left - held.x) / box.width - 0.03) / 0.94;
    const column = Math.min(Math.max(share, 0), 1) * (ground.periods.length - 1);
    month = Math.round(column);
    const depth = depthAt(ground, month, scene.height(event.clientY - box.top - held.y));
    layer = Math.round(depth);
    // The corer follows the hand between layers, and settles on one when let go.
    scene.set(depth, column, true);
    dug = true;
  }
  function release() {
    held = null;
    scene.set(layer, month);
  }

  function look(event) {
    if (event.pointerType !== "mouse" || reduced) return;
    scene?.look(event.clientX / innerWidth - 0.5, 0.5 - event.clientY / innerHeight);
  }
</script>

<svelte:window onpointermove={look} />

<section class="surface" aria-label="What was known, layer by layer">
  <picture>
    <source media="(max-width: 700px)" srcset="{import.meta.env.BASE_URL}art/bog-tall.webp" />
    <img
      class="bog"
      bind:this={art}
      src="{import.meta.env.BASE_URL}art/bog.webp"
      alt=""
      width="2400"
      height="1025"
      fetchpriority="high"
    />
  </picture>
  <canvas class="bog moving" class:alive bind:this={moving} aria-hidden="true"></canvas>
  <canvas class="bog" bind:this={sky} aria-hidden="true"></canvas>

  <div class="words">
    <h1>What did Ireland know, and&nbsp;when?</h1>
    <p>
      Official figures get corrected for years, and the old ones disappear from the download.
      Vintage keeps every version it can find. Dig down to go back.
    </p>
  </div>

  <div class="field" bind:this={field}>
    <canvas class="flat" bind:this={flat} aria-hidden="true"></canvas>
    <canvas class="deep" class:shown={deep} bind:this={canvas} aria-hidden="true"></canvas>

    {#if view && ground}
      {#each view.years as mark (mark.year)}
        <span
          class="year"
          class:later={Number(mark.year) > Number(day.slice(0, 4))}
          class:under={mark.y > view.level - 26 && mark.y < view.level + 36}
          style:translate="0 {mark.y}px">{mark.year}</span
        >
      {/each}
      {#if layer !== newest}
        <span class="level" style:translate="0 {view.level}px">{dayLabel(day)}</span>
      {/if}
      {#if beyond}
        <span class="beyond" style:translate="{view.end.x + 14}px {view.end.y}px">
          Nothing out yet after {periodLabel(past)}
        </span>
      {/if}
      <div
        class="handle"
        role="presentation"
        style:translate="{view.handle.x}px {view.handle.y}px"
        onpointerdown={grab}
        onpointermove={drag}
        onpointerup={release}
        onpointercancel={release}
      >
        <!-- The reading goes with the corer, since the full one can be off the screen. -->
        <span class="hint" class:reading={dug} class:left={view.handle.x > field.clientWidth - 230}>
          {#if !dug}
            Drag down
          {:else}
            {periodLabel(period)}
            <strong>{known === undefined ? "not out yet" : value(known, UNIT)}</strong>
          {/if}
        </span>
      </div>
    {/if}

    {#if failed}
      <div class="card">
        <p>The figures didn’t load.</p>
        <button onclick={load}>Try again</button>
      </div>
    {:else if ground}
      <div class="card" bind:this={card}>
        <p class="when">Known by {dayLabel(day)}</p>
        <p class="what">Unemployment in {periodLabel(period)}</p>
        <p class="figure" aria-live="polite">
          {#if known === undefined}
            <span class="none">Not published yet</span>
          {:else}
            {value(known, UNIT)}
          {/if}
        </p>
        <p class="since">
          {#if known === undefined}
            Dig back up and it appears.
          {:else if layer === newest}
            That’s the latest figure. It was first published as <em>{value(first, UNIT)}</em>.
          {:else if known === latest}
            It’s the same today.
          {:else}
            Today the same month reads <strong>{value(latest, UNIT)}</strong>.
          {/if}
        </p>
        <Slider
          label="Date you’re looking from"
          max={newest}
          bind:value={layer}
          oninput={() => (dug = true)}
          text={dayLabel(day)}
        />
        <Slider
          label="Month you’re asking about"
          max={ground.periods.length - 1}
          bind:value={month}
          text={periodLabel(period)}
        />
        <p class="source">
          Every layer is one monthly edition of the OECD’s figures for Ireland. Heights show the
          shape, not a scale.
        </p>
      </div>
    {/if}
  </div>
</section>

<style>
  .surface {
    --top: 74svh;
    position: relative;
    min-height: 640px;
    background: linear-gradient(var(--sky), var(--mist) 40svh, var(--deep) 100svh, transparent 125svh);
    overflow: clip;
  }
  .bog {
    position: absolute;
    inset: 0 0 auto;
    width: 100%;
    height: calc(var(--top) + 9svh);
    object-fit: cover;
    object-position: 50% 100%;
  }
  .words {
    position: relative;
    height: var(--top);
    padding: clamp(76px, 11svh, 120px) var(--gutter) 0;
    color: var(--ink);
  }
  h1 {
    max-width: 13ch;
    font-size: clamp(42px, 6.1vw, 96px);
  }
  .words p {
    max-width: 46ch;
    margin-top: 18px;
    font-size: clamp(17px, 1.35vw, 20px);
    line-height: 1.5;
  }
  .field {
    position: relative;
    height: 134svh;
    min-height: 860px;
    margin-top: -42svh;
  }
  .moving {
    opacity: 0;
    transition: opacity 600ms;
  }
  .moving.alive {
    opacity: 1;
  }
  .flat,
  .deep {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
    /* The cut runs out into the peat the rest of the page is set on. */
    mask-image: linear-gradient(#000 82%, transparent);
  }
  .deep {
    opacity: 0;
    transition: opacity 900ms var(--settle);
  }
  .deep.shown {
    opacity: 1;
  }
  .flat:has(+ .shown) {
    opacity: 0;
    transition: opacity 300ms 700ms;
  }
  .year {
    position: absolute;
    top: 0;
    left: var(--gutter);
    margin-top: -1.5em;
    font: 500 13px/1 var(--text);
    color: var(--cotton);
    text-shadow: 0 0 6px var(--deep), 0 0 2px var(--deep);
    transition: opacity 300ms;
  }
  .year.later {
    opacity: 0.7;
  }
  .year.under {
    opacity: 0;
  }
  .level,
  .beyond {
    position: absolute;
    top: 0;
    left: 0;
    font: 600 13px/1 var(--text);
    white-space: nowrap;
  }
  .level {
    left: var(--gutter);
    margin: -30px 0 0 -8px;
    padding: 5px 8px;
    border-radius: 4px;
    background: var(--deep);
    color: var(--asphodel);
  }
  .beyond {
    margin-top: 6px;
    font-weight: 500;
    color: var(--lichen);
  }
  .handle {
    position: absolute;
    top: -36px;
    left: -60px;
    width: 120px;
    height: 72px;
    cursor: grab;
    touch-action: none;
  }
  .handle:active {
    cursor: grabbing;
  }
  .hint {
    position: absolute;
    left: calc(100% + 2px);
    top: 18px;
    padding: 7px 12px;
    border-radius: 4px;
    background: var(--ink);
    color: var(--cotton);
    font: 600 14px/1 var(--text);
    white-space: nowrap;
  }
  .hint.reading {
    padding: 9px 12px;
    font-weight: 500;
  }
  .hint.left {
    left: auto;
    right: calc(100% + 2px);
  }
  .hint strong {
    margin-left: 6px;
    color: var(--asphodel);
  }
  .card {
    position: absolute;
    right: var(--gutter);
    bottom: 7svh;
    z-index: 1;
    width: min(380px, calc(100% - 2 * var(--gutter)));
    display: grid;
    gap: 6px;
  }
  /* Dark peat behind the words, for when the ground reaches this far. */
  .card::before {
    content: "";
    position: absolute;
    inset: -26px -34px;
    z-index: -1;
    border-radius: 30px;
    background: var(--deep);
    opacity: 0.9;
    filter: blur(16px);
  }
  .when {
    color: var(--asphodel);
    font-weight: 600;
  }
  .what {
    font-size: 19px;
  }
  .figure {
    font: 500 clamp(64px, 7vw, 104px)/1 var(--display);
    font-variant-numeric: lining-nums;
    letter-spacing: -0.03em;
  }
  .none {
    font-size: 0.42em;
    letter-spacing: -0.01em;
  }
  .since {
    min-height: 3.1em;
  }
  .since em {
    color: var(--heather-light);
    font-style: normal;
    font-weight: 600;
  }
  .source {
    margin-top: 10px;
    font-size: 13px;
    color: var(--lichen);
  }
  button {
    justify-self: start;
    padding: 12px 18px;
    border: 0;
    border-radius: 4px;
    background: var(--asphodel);
    color: var(--ink);
    font: 600 16px/1 var(--text);
    cursor: pointer;
  }
  /* On a narrow screen the reading gets its own ground, under the oldest layer. */
  @media (max-width: 1099px) {
    .field {
      --ground: 88svh;
      height: auto;
      min-height: 0;
      margin-top: -32svh;
      padding: calc(var(--ground) * 0.92) var(--gutter) 40px;
    }
    .flat,
    .deep {
      height: var(--ground);
    }
    .card {
      position: relative;
      right: auto;
      bottom: auto;
      width: auto;
    }
    .card::before {
      display: none;
    }
  }
  @media (max-width: 700px) {
    .figure {
      font-size: 68px;
    }
    .since {
      min-height: 0;
    }
  }
</style>
