<script>
  // One figure and every value it has had, as a core pulled from the ground. The oldest version is
  // at the bottom. Each band points to the value it held.
  import { onMount } from "svelte";
  import { read } from "../lib/data.js";
  import { change, dayLabel, periodLabel, value } from "../lib/format.js";
  import { ramp, tint } from "../lib/ground.js";
  import { mostRevised } from "../lib/known.js";
  import { reduced } from "../lib/motion.js";
  import { veilUrl } from "../lib/peat.js";
  import Slider from "../lib/Slider.svelte";

  let fibres = $state("");
  onMount(() => {
    veilUrl(1.6).then((url) => (fibres = url));
    return () => URL.revokeObjectURL(fibres);
  });

  let { archive } = $props();
  const SERIES = "oecd_gdp_growth";
  const unit = $derived(archive.series.find((s) => s.series_id === SERIES).unit);

  let found = $state.raw(null);
  read(SERIES).then((rows) => (found = mostRevised(rows)), () => {});

  const list = $derived(found?.list ?? []);
  let at = $state(0);
  const row = $derived(list[at]);
  const last = $derived(list.length - 1);
  const monthOf = (r) => dayLabel(r[2]).replace(/^\d+ /, "");
  const quarter = $derived(found && found.period.replace(/^(\d+)-Q(\d)$/, (_, y, q) => `${["first", "second", "third", "last"][q - 1]} quarter of ${y}`));

  // On a wide screen the core is read by scrolling: one short stop, at the page's own pace.
  let section;
  function follow() {
    if (!section || !list.length || reduced || innerWidth < 900) return;
    const box = section.getBoundingClientRect();
    const run = box.height - innerHeight;
    if (run < 50 || box.top > innerHeight || box.bottom < 0) return;
    const share = Math.min(Math.max(-box.top / (run * 0.9), 0), 1);
    at = Math.round(share * last);
  }

  let width = $state(600);
  const H = $derived(width < 460 ? 400 : 560);
  const TUBE = 92;
  const band = $derived((H - 40) / Math.max(list.length, 1));
  const y = (i) => H - 20 - (i + 0.5) * band;
  const most = $derived(Math.max(...list.map((r) => r[1]), 1));
  const least = $derived(Math.min(...list.map((r) => r[1]), 0));
  const x = (v) => TUBE + 60 + ((v - least) / (most - least)) * (width - TUBE - 100);
  const ticks = $derived(Array.from({ length: 4 }, (_, i) => i * 5).filter((t) => t >= least && t <= most));
  const shade = (i) => `rgb(${ramp(1 - i / Math.max(last, 1)).map((c) => Math.round(c * tint(i)))})`;
  const walk = $derived(list.map((r, i) => `${i ? "L" : "M"}${x(r[1])} ${y(i)}`).join(""));

  function pick(event) {
    const box = event.currentTarget.getBoundingClientRect();
    const i = Math.round((H - 20 - ((event.clientY - box.top) / box.height) * H) / band - 0.5);
    at = Math.min(Math.max(i, 0), last);
  }
</script>

<svelte:window onscroll={follow} onresize={follow} />

<section id="one-figure" bind:this={section}>
  <div class="stage">
    {#if found}
      <div class="words">
        <h2>One figure, {list.length} versions</h2>
        <p class="lede">
          In {new Date(list[0][2]).toLocaleString("en-IE", { month: "long", year: "numeric", timeZone: "UTC" })},
          Irish GDP growth for the {quarter} was put at {value(list[0][1], unit)}. It now reads
          {value(list[last][1], unit)}. Same three months.
        </p>
        <p class="figure" class:now={at === last} class:first={at === 0}>{value(row[1], unit)}</p>
        <p class="when" aria-live="polite">
          {#if at === 0}
            First published, {monthOf(row)}
          {:else}
            Version {at + 1}, {monthOf(row)}. {change(row[1] - list[0][1], unit)} from the first.
          {/if}
        </p>
        <div class="versions">
          <Slider label="Version" max={last} bind:value={at} text="{value(row[1], unit)}, {monthOf(row)}" />
        </div>
      </div>

      <div class="core" bind:clientWidth={width}>
        <!-- The slider does the same by keyboard. -->
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
        <svg
          class:first={at === 0}
          viewBox="0 0 {width} {H}"
          height={H}
          role="img"
          aria-label="Every published value for {periodLabel(found.period)}, from {value(list[0][1], unit)} to {value(list[last][1], unit)}"
          onclick={pick}
          onpointermove={(e) => (e.pointerType === "mouse" ? pick(e) : null)}
        >
          <defs>
            <linearGradient id="round" x1="0" x2="1">
              <stop offset="0" stop-color="#000" stop-opacity=".55" />
              <stop offset=".32" stop-color="#fff" stop-opacity=".14" />
              <stop offset=".6" stop-color="#000" stop-opacity=".08" />
              <stop offset="1" stop-color="#000" stop-opacity=".6" />
            </linearGradient>
            <!-- Cut across, so both ends show the curve of the tube. -->
            <clipPath id="tube">
              <path d="M0 20q{TUBE / 2} 16 {TUBE} 0V{H - 20}q{-TUBE / 2} 16 {-TUBE} 0z" />
            </clipPath>
          </defs>
          {#each ticks as t}
            <line class="rule" x1={x(t)} x2={x(t)} y1="14" y2={H - 20} />
            <text class="tick" x={x(t)} y={H - 2} text-anchor="middle">{t}%</text>
          {/each}
          <g clip-path="url(#tube)">
            <!-- Newest first, so each older band lies over the foot of the one above it. -->
            {#each list as _, i}
              {@const k = last - i}
              <path d="M0 {y(k) - band / 2}q{TUBE / 2} 16 {TUBE} 0V{H}H0z" fill={shade(k)} />
            {/each}
            {#if fibres}<image href={fibres} x="-40" y="0" width="700" height="700" />{/if}
            <rect x="0" y="0" width={TUBE} height={H} fill="url(#round)" />
          </g>
          <path class="walk" d={walk} />
          <line class="pointer" x1={TUBE} x2={x(row[1])} y1={y(at)} y2={y(at)} />
          <rect class="chosen" x="-1" y={y(at) - Math.max(band / 2, 3)} width={TUBE + 2} height={Math.max(band, 6)} />
          {#each list as r, i (r[2])}
            <circle
              class="dot"
              class:first={i === 0}
              class:now={i === last}
              class:on={i === at}
              cx={x(r[1])}
              cy={y(i)}
              r={i === at ? 7 : i === 0 || i === last ? 5.5 : 3.2}
            />
          {/each}
        </svg>
        <p class="note">
          Newest at the top. Figures from the OECD’s monthly editions, with growth worked out here
          from the levels in each one.
        </p>
      </div>
    {/if}
  </div>
</section>

<style>
  section {
    min-height: 240svh;
  }
  .stage {
    position: sticky;
    top: 0;
    min-height: 100svh;
    display: grid;
    grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.2fr);
    gap: clamp(32px, 6vw, 110px);
    align-items: center;
    padding: 40px var(--gutter);
  }
  .words {
    display: grid;
    gap: 14px;
  }
  .figure {
    margin-top: 14px;
    font: 500 clamp(76px, 10vw, 168px)/0.95 var(--display);
    font-variant-numeric: lining-nums;
    letter-spacing: -0.04em;
  }
  .figure.first {
    color: var(--heather-light);
  }
  .figure.now {
    color: var(--asphodel);
  }
  .when {
    min-height: 3.1em;
    color: var(--lichen);
  }
  .versions {
    max-width: 420px;
  }
  .core {
    min-width: 0;
  }
  svg {
    --picked: var(--asphodel);
    display: block;
    width: 100%;
    height: auto;
    max-height: 72svh;
    cursor: pointer;
    overflow: visible;
  }
  svg.first {
    --picked: var(--heather-light);
  }
  .rule {
    stroke: rgb(246 244 236 / 0.12);
  }
  .tick {
    fill: var(--lichen);
    font: 13px var(--text);
  }
  .walk {
    fill: none;
    stroke: rgb(246 244 236 / 0.28);
    stroke-width: 1.2;
  }
  .pointer {
    stroke: var(--picked);
    stroke-width: 1.5;
  }
  .chosen {
    fill: none;
    stroke: var(--picked);
    stroke-width: 2.5;
  }
  .dot {
    fill: var(--lichen);
  }
  .dot.first {
    fill: var(--heather-light);
  }
  .dot.now {
    fill: var(--asphodel);
  }
  .dot.on {
    fill: var(--picked);
  }
  .note {
    margin-top: 14px;
    font-size: 14px;
    color: var(--lichen);
    max-width: 56ch;
  }
  @media (max-width: 899px), (prefers-reduced-motion: reduce) {
    section {
      min-height: 0;
    }
    .stage {
      position: static;
      min-height: 0;
      padding-block: 60px;
    }
  }
  @media (max-width: 899px) {
    .stage {
      grid-template-columns: minmax(0, 1fr);
    }
    .when {
      min-height: 0;
    }
  }
</style>
