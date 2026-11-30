<script>
  // The single largest revision on record for one series: every version of that period,
  // in the order they were published. All values come from the API's history.
  import { extent } from "d3-array";
  import { scaleLinear, scaleUtc } from "d3-scale";
  import { curveStepAfter, line } from "d3-shape";
  import { get } from "../lib/api.svelte.js";
  import { change, dayLabel, periodLabel, shortTitle, value } from "../lib/format.js";
  import { morph } from "../lib/count.js";
  import { open } from "../lib/selection.svelte.js";

  let { series = [] } = $props();

  const sourced = $derived(series.filter((s) => s.data_status === "source_history"));
  let chosen = $state(null);
  let history = $state({});
  const entry = $derived(sourced.find((s) => s.series_id === chosen) ?? sourced[0]);

  $effect(() => {
    for (const s of sourced) {
      get(`/series/${s.series_id}/history`).then((h) => (history[s.series_id] = h.vintages));
    }
  });

  // The period whose latest value is furthest from its first published one. Periods already in
  // the oldest edition on record are skipped, as their true first release may be older still.
  function biggest(rows) {
    const oldest = rows.reduce((min, row) => (row.published_at < min ? row.published_at : min), rows[0].published_at);
    const byPeriod = Map.groupBy(rows, (row) => row.period);
    let best = null;
    for (const [period, versions] of byPeriod) {
      const first = versions[0];
      const latest = versions.at(-1);
      if (versions.length < 2 || first.published_at === oldest) continue;
      if (first.value === null || latest.value === null) continue;
      const moved = Math.abs(latest.value - first.value);
      if (!best || moved > best.moved) best = { period, versions, first, latest, moved };
    }
    return best;
  }

  const story = $derived(entry && history[entry.series_id] ? biggest(history[entry.series_id]) : null);

  let width = $state(640);
  const height = 260;
  const pad = { t: 20, r: 24, b: 32, l: 64 };
  const x = $derived(
    story
      ? scaleUtc()
          .domain(extent(story.versions, (v) => new Date(v.published_at)))
          .range([pad.l, width - pad.r])
      : null,
  );
  const y = $derived(
    story
      ? scaleLinear()
          .domain(extent(story.versions, (v) => v.value))
          .nice()
          .range([height - pad.b, pad.t])
      : null,
  );
  const path = $derived(
    story
      ? line()
          .curve(curveStepAfter)
          .x((v) => x(new Date(v.published_at)))
          .y((v) => y(v.value))(story.versions)
      : "",
  );

</script>

<section id="spotlight">
  <div class="head reveal">
    <p class="eyebrow">The biggest revision on record</p>
    <h2>Same period, different answer</h2>
  </div>

  <div class="tabs" role="group" aria-label="Series">
    {#each sourced as s (s.series_id)}
      <button
        aria-pressed={s.series_id === entry?.series_id}
        class:on={s.series_id === entry?.series_id}
        onclick={() => (chosen = s.series_id)}
      >
        {shortTitle(s.title)}
      </button>
    {/each}
  </div>

  {#if story}
    <div class="stage">
      <div class="numbers">
        <p class="period">{shortTitle(entry.title)}, {periodLabel(story.period)}</p>
        <div class="pair">
          <div>
            <span class="eyebrow">First published</span>
            <strong class="num first">{value(story.first.value, entry.unit)}</strong>
            <span class="when">in the edition of {dayLabel(story.first.published_at)}</span>
          </div>
          <div>
            <span class="eyebrow">Now</span>
            <strong class="num now" use:morph={{ from: story.first.value, to: story.latest.value, format: (v) => value(v, entry.unit) }}></strong>
            <span class="when">unchanged since {dayLabel(story.latest.published_at)}</span>
          </div>
        </div>
        <p class="moved">
          Revised {story.versions.length - 1} times, by
          <span class="num">{change(story.latest.value - story.first.value, entry.unit)}</span> in all.
        </p>
        <button class="button quiet" onclick={() => open(entry.series_id)}>See this series in the archive</button>
      </div>

      <figure class="chart" bind:clientWidth={width}>
        {#key `${entry.series_id}-${story.period}`}
          <svg {width} {height} role="img" aria-label="Every published value of {periodLabel(story.period)}, by publication date">
            {#each y.ticks(4) as tick}
              <line class="grid" x1={pad.l} x2={width - pad.r} y1={y(tick)} y2={y(tick)} />
              <text class="tick num" x={pad.l - 10} y={y(tick)} text-anchor="end" dy="0.32em">{value(tick, entry.unit)}</text>
            {/each}
            {#each x.ticks(width < 520 ? 3 : 5) as tick}
              <text class="tick num" x={x(tick)} y={height - 8} text-anchor="middle">{tick.getUTCFullYear()}</text>
            {/each}
            <path class="steps" d={path} pathLength="1" />
            {#each story.versions as v, i}
              <circle
                class="version"
                class:latest={i === story.versions.length - 1}
                cx={x(new Date(v.published_at))}
                cy={y(v.value)}
                r={i === story.versions.length - 1 ? 5.5 : 4}
                style:animation-delay="{300 + (i / story.versions.length) * 1600}ms"
              >
                <title>{value(v.value, entry.unit)}, published {dayLabel(v.published_at)}</title>
              </circle>
            {/each}
          </svg>
        {/key}
        <figcaption>
          Each dot is one published value of {periodLabel(story.period)}, placed at the date it was
          published. OECD figures{entry.unit.startsWith("% change") ? ", with growth computed by this archive from each edition" : ""}.
        </figcaption>
      </figure>
    </div>
  {:else}
    <p class="quiet">Developing…</p>
  {/if}
</section>

<style>
  .head {
    display: grid;
    gap: 14px;
    margin-bottom: 28px;
  }
  h2 {
    font-size: clamp(36px, 4.6vw, 68px);
  }
  .tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 36px;
  }
  .tabs button {
    font: 500 14px/1 var(--display);
    color: var(--bone-dim);
    background: transparent;
    border: 1px solid var(--line);
    padding: 10px 14px;
    cursor: pointer;
  }
  .tabs button.on {
    color: var(--bone);
    border-color: var(--safelight);
    box-shadow: inset 0 -2px 0 var(--safelight);
  }
  .stage {
    display: grid;
    grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.4fr);
    gap: clamp(28px, 5vw, 72px);
    align-items: center;
  }
  .numbers {
    display: grid;
    gap: 20px;
    justify-items: start;
  }
  .period {
    font-size: 18px;
    color: var(--bone-dim);
  }
  .pair {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 28px;
  }
  .pair div {
    display: grid;
    gap: 6px;
  }
  .pair strong {
    font-size: clamp(40px, 5vw, 72px);
    font-weight: 500;
    line-height: 1;
  }
  .first {
    color: var(--muted);
    text-decoration: line-through;
    text-decoration-color: var(--safelight);
    text-decoration-thickness: 2px;
  }
  .now {
    color: var(--safelight);
  }
  .when {
    font-size: 13px;
    color: var(--muted);
  }
  .moved {
    font-size: 17px;
    max-width: 40ch;
  }
  .chart {
    margin: 0;
    display: grid;
    gap: 12px;
    min-width: 0;
    contain: inline-size;
  }
  svg {
    display: block;
    overflow: visible;
  }
  .grid {
    stroke: var(--line);
  }
  .tick {
    fill: var(--muted);
    font-size: 11px;
  }
  .steps {
    fill: none;
    stroke: var(--bone-dim);
    stroke-width: 1.5;
    stroke-dasharray: 1;
    animation: draw 2s var(--ease-out) both;
  }
  .version {
    fill: var(--ink);
    stroke: var(--bone-dim);
    stroke-width: 1.5;
    animation: appear 0.5s var(--ease-out) both;
  }
  .version.latest {
    fill: var(--safelight);
    stroke: var(--ink);
    stroke-width: 2;
  }
  figcaption {
    font-size: 13px;
    color: var(--muted);
    max-width: 62ch;
  }
  .quiet {
    color: var(--muted);
  }
  @keyframes draw {
    from {
      stroke-dashoffset: 1;
    }
    to {
      stroke-dashoffset: 0;
    }
  }
  @keyframes appear {
    from {
      opacity: 0;
      transform: scale(0.4);
    }
  }
  .version {
    transform-box: fill-box;
    transform-origin: center;
  }
  :global(html.reduce-motion) .steps,
  :global(html.reduce-motion) .version {
    animation: none;
  }
  @media (prefers-reduced-motion: reduce) {
    .steps,
    .version {
      animation: none;
    }
  }
  @media (max-width: 900px) {
    .stage {
      grid-template-columns: 1fr;
    }
  }
</style>
