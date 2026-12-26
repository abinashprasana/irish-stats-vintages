<script>
  // Every series, any date. The same ground as the first screen, or a plain chart of it.
  import { ticks } from "d3-array";
  import { read } from "../lib/data.js";
  import { dayLabel, isPercent, periodLabel, unitLabel, value } from "../lib/format.js";
  import { columnX, depthAt, drawFlat, shape, surface } from "../lib/ground.js";
  import { mostRevised } from "../lib/known.js";
  import { nameOf } from "../lib/names.js";
  import { reduced } from "../lib/motion.js";
  import { peat } from "../lib/peat.js";
  import Slider from "../lib/Slider.svelte";

  let { series } = $props();
  const FIT = { view: 9.4, top: 0.15 };

  let id = $state("oecd_retail_volume_growth");
  let view = $state("layers");
  let ground = $state.raw(null);
  let failed = $state(false);
  let layer = $state(0);
  let month = $state(0);
  let playing = $state(false);
  let matted = $state(false);
  peat.then(() => (matted = true));
  let canvas = $state();
  let width = $state(900);
  const height = $derived(width < 700 ? 340 : 480);

  const entry = $derived(series.find((s) => s.series_id === id));
  const unit = $derived(entry.unit);
  const newest = $derived(ground ? ground.count - 1 : 0);
  const day = $derived(ground?.days[layer]);
  const period = $derived(ground?.periods[month]);
  const now = $derived(ground?.layers[layer] ?? []);
  const latest = $derived(ground?.layers[newest] ?? []);
  // Every different value the chosen period has had, oldest first.
  const history = $derived(
    ground
      ? ground.layers.flatMap((l, k) =>
          l[month] !== undefined && l[month] !== ground.layers[k - 1]?.[month] ? [{ k, v: l[month] }] : [],
        )
      : [],
  );

  async function load(wanted) {
    failed = false;
    playing = false;
    try {
      const rows = await read(wanted);
      const found = shape(rows);
      if (wanted !== id) return; // another series was chosen while this one loaded
      ground = found;
      layer = found.count - 1;
      // Open on the period with the most to show.
      const busiest = mostRevised(rows)?.period;
      month = busiest ? found.periods.indexOf(busiest) : found.ends[layer];
    } catch {
      if (wanted === id) failed = true;
    }
  }
  $effect(() => {
    load(id);
  });
  $effect(() => {
    matted; // drawn again once the fibres are ready
    if (view === "layers" && canvas && ground && width && height) drawFlat(canvas, ground, layer, FIT);
  });

  async function replay() {
    if (playing) return (playing = false);
    playing = true;
    const from = ground;
    const pause = reduced ? 260 : Math.min(Math.max(9000 / from.count, 70), 900);
    for (let k = layer >= newest ? 0 : layer; k < from.count; k++) {
      if (!playing || ground !== from) return;
      layer = k;
      await new Promise((done) => setTimeout(done, pause));
    }
    playing = false;
  }

  function pick(event) {
    const box = event.currentTarget.getBoundingClientRect();
    const across = (event.clientX - box.left) / box.width;
    const n = ground.periods.length;
    month = Math.round(Math.min(Math.max((across - 0.03) / 0.94, 0), 1) * (n - 1));
    if (view !== "layers") return;
    const down = (event.clientY - box.top) / box.height;
    layer = Math.round(depthAt(ground, month, (FIT.top - down) * FIT.view));
    playing = false;
  }
  // Where the chosen period meets the chosen date.
  const spot = $derived(
    ground && now[month] !== undefined && now[month] !== null
      ? view === "layers"
        ? (FIT.top - surface(ground, layer, month) / FIT.view) * height
        : py(now[month])
      : null,
  );

  const px = (i) => (columnX(i, ground.periods.length) + 0.5) * width;
  const seen = $derived([...now, ...latest].filter((v) => v !== undefined && v !== null));
  const low = $derived(Math.min(...seen));
  const high = $derived(Math.max(...seen));
  const py = $derived((v) => 24 + (1 - (v - low) / (high - low || 1)) * (height - 64));
  const trace = $derived((values) => {
    let pen = "M";
    return values.reduce((d, v, i) => {
      if (v === undefined || v === null) return (pen = "M"), d;
      const step = `${pen}${px(i).toFixed(1)} ${py(v).toFixed(1)}`;
      pen = "L";
      return d + step;
    }, "");
  });
  const years = $derived.by(() => {
    if (!ground) return [];
    const firsts = ground.periods.flatMap((p, i) => (/-(01|Q1)$/.test(p) ? [{ i, year: p.slice(0, 4) }] : []));
    const every = Math.ceil(firsts.length / (width < 700 ? 4 : 9));
    return firsts.filter((_, i) => i % every === 0);
  });
  const table = $derived(
    now.flatMap((v, i) => (v === undefined ? [] : [{ period: ground.periods[i], v }])).slice(-24).reverse(),
  );
</script>

<section id="dig">
  <h2>Dig anywhere</h2>
  <p class="lede">Pick a series and dig to a date. You’ll see only what had been published by then.</p>

  <div class="names" role="group" aria-label="Series">
    {#each series as s (s.series_id)}
      <button class="pill" aria-pressed={s.series_id === id} onclick={() => (id = s.series_id)}>{nameOf(s)}</button>
    {/each}
  </div>

  {#if failed}
    <p>This series didn’t load.</p>
    <button class="button" onclick={() => load(id)}>Try again</button>
  {:else if ground}
    <div class="bar">
      <div class="known">
        <p>Known by <strong>{dayLabel(day)}</strong></p>
        <Slider label="Date" unseen max={newest} bind:value={layer} oninput={() => (playing = false)} text={dayLabel(day)} />
      </div>
      <button class="button" onclick={replay} aria-pressed={playing} disabled={ground.count < 2}>
        {playing ? "Stop" : "Play from the start"}
      </button>
      <div class="views" role="group" aria-label="Show as">
        <button class="pill" aria-pressed={view === "layers"} onclick={() => (view = "layers")}>Layers</button>
        <button class="pill" aria-pressed={view === "chart"} onclick={() => (view = "chart")}>Chart</button>
      </div>
    </div>

    <!-- The sliders do the same by keyboard. A click, not a press, so scrolling past on a phone
         changes nothing. -->
    <!-- svelte-ignore a11y_no_static_element_interactions, a11y_click_events_have_key_events -->
    <div
      class="plate"
      class:chart={view === "chart"}
      bind:clientWidth={width}
      style:height="{height}px"
      onclick={pick}
      onpointermove={(e) => (e.pointerType === "mouse" && e.buttons === 1 ? pick(e) : null)}
    >
      {#if view === "layers"}
        <canvas bind:this={canvas}>{nameOf(entry)} as known by {dayLabel(day)}, over every older version.</canvas>
      {/if}
      <svg {width} {height} aria-hidden={view === "layers"} role="img" aria-label="{nameOf(entry)} as known by {dayLabel(day)}">
        {#if view === "chart"}
          {#each ticks(low, high, 4) as t}
            <line class="rule" x1="0" x2={width} y1={py(t)} y2={py(t)} />
            <text class="tick" x="8" y={py(t) - 6}>{isPercent(unit) ? `${t < 0 ? "−" : ""}${Math.abs(t)}%` : value(t, unit)}</text>
          {/each}
          <path class="later" d={trace(latest)} />
          <path class="now" d={trace(now)} />
        {/if}
        <line class="chosen" x1={px(month)} x2={px(month)} y1="0" y2={height - 24} />
        {#if spot !== null}<circle class="spot" cx={px(month)} cy={spot} r="7" />{/if}
        {#each years as { i, year } (year)}
          <text class="tick year" x={px(i)} y={height - 8}>{year}</text>
        {/each}
      </svg>
    </div>
    <p class="caption">
      {nameOf(entry)}, {unitLabel(unit)}.
      {#if view === "chart"}
        Gold is what was known then. The thin line is today’s version.
      {:else}
        One layer for each release held. Heights show the shape, not a scale.
      {/if}
      {ground.count} releases, the first from {dayLabel(ground.days[0])}.
    </p>

    <div class="read">
      <div class="controls">
        <Slider
          label="Period"
          max={ground.periods.length - 1}
          bind:value={month}
          text={periodLabel(period)}
        />
        <p class="note">
          {view === "layers"
            ? "Or pick any spot in the ground. Across is the period, down is the date."
            : "Or pick any spot on the chart."}
        </p>
      </div>
      <div>
        <h3>{periodLabel(period)}</h3>
        <p class="figure">{now[month] === undefined ? "Not published yet" : value(now[month], unit)}</p>
      </div>
      <div class="history">
        <h3>{history.length === 1 ? "The only version so far" : `All ${history.length} versions`}</h3>
        <ol class:more={history.length > 5}>
          {#each [...history].reverse() as h (h.k)}
            <li class:later={h.k > layer}>
              <span>{value(h.v, unit, true)}</span>
              <span>{dayLabel(ground.days[h.k])}{h.k > layer ? ", not out yet" : ""}</span>
            </li>
          {/each}
        </ol>
      </div>
    </div>

    <details>
      <summary>The latest 24 periods as a table</summary>
      <table>
        <thead><tr><th scope="col">Period</th><th scope="col">Known by {dayLabel(day)}</th></tr></thead>
        <tbody>
          {#each table as r (r.period)}<tr><td>{periodLabel(r.period)}</td><td>{value(r.v, unit, true)}</td></tr>{/each}
        </tbody>
      </table>
    </details>
  {/if}
</section>

<style>
  .names,
  .views {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .names {
    margin: 32px 0 28px;
  }
  .bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 14px 24px;
    margin-bottom: 16px;
  }
  .known {
    flex: 1 1 280px;
    max-width: 440px;
    margin-right: auto;
  }
  .known p {
    font-size: 21px;
  }
  .note {
    font-size: 14px;
    color: var(--lichen);
  }
  .spot {
    fill: var(--deep);
    stroke: var(--asphodel);
    stroke-width: 4;
  }
  .known strong {
    color: var(--asphodel);
  }
  .plate {
    position: relative;
    margin-inline: calc(-1 * var(--gutter)) calc(-1 * var(--right, var(--gutter)));
    cursor: pointer;
  }
  canvas {
    mask-image: linear-gradient(#000 80%, transparent);
  }
  canvas,
  svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
  }
  .rule {
    stroke: rgb(246 244 236 / 0.13);
  }
  .tick {
    fill: var(--lichen);
    font: 13px var(--text);
  }
  .year {
    paint-order: stroke;
    stroke: var(--deep);
    stroke-width: 3px;
  }
  .now,
  .later {
    fill: none;
    stroke-linejoin: round;
  }
  .now {
    stroke: var(--asphodel);
    stroke-width: 2.6;
  }
  .later {
    stroke: var(--lichen);
    stroke-width: 1;
    opacity: 0.65;
  }
  .chosen {
    stroke: var(--cotton);
    stroke-dasharray: 2 4;
  }
  .caption {
    margin-top: 12px;
    font-size: 14px;
    color: var(--lichen);
  }
  .read {
    display: grid;
    grid-template-columns: 1.1fr 1fr 1.2fr;
    gap: 32px clamp(28px, 5vw, 80px);
    margin-top: 32px;
  }
  .controls {
    display: grid;
    gap: 14px;
    align-content: start;
  }
  h3 {
    font: 600 17px/1.3 var(--text);
  }
  .figure {
    margin-top: 6px;
    font: 500 clamp(38px, 4.4vw, 66px)/1.05 var(--display);
    font-variant-numeric: lining-nums;
    letter-spacing: -0.025em;
  }
  ol {
    list-style: none;
    margin: 10px 0 0;
    padding: 0;
    max-height: 214px;
    overflow: auto;
    scrollbar-width: thin;
    scrollbar-color: rgb(201 195 178 / 0.5) transparent;
  }
  /* Fades where there is more to scroll to. */
  ol.more {
    padding-bottom: 28px;
    mask-image: linear-gradient(#000 calc(100% - 44px), transparent);
  }
  li {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding: 6px 8px 6px 0;
  }
  li span + span {
    color: var(--lichen);
  }
  li.later {
    color: var(--lichen);
    font-style: italic;
  }
  details {
    margin-top: 28px;
  }
  summary {
    cursor: pointer;
  }
  table {
    margin-top: 12px;
    border-spacing: 0 6px;
  }
  th,
  td {
    padding-right: 40px;
    text-align: left;
  }
  @media (max-width: 899px) {
    .read {
      grid-template-columns: minmax(0, 1fr);
      gap: 24px;
      margin-top: 20px;
    }
  }
  /* The names run off the side on a phone, to be swiped, not stacked five deep. */
  @media (max-width: 700px) {
    .bar {
      gap: 12px 8px;
    }
    .bar .known {
      flex-basis: 100%;
    }
    .names {
      flex-wrap: nowrap;
      margin: 24px calc(-1 * var(--gutter)) 20px;
      padding-inline: var(--gutter);
      overflow-x: auto;
      scrollbar-width: none;
    }
    .names .pill {
      flex: none;
    }
  }
</style>
