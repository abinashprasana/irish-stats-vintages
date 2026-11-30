<script>
  // One line chart for the whole site. When the data changes, the new print develops
  // from blurred to sharp and the old one fades behind it.
  import { extent, bisector } from "d3-array";
  import { scaleLinear, scaleUtc } from "d3-scale";
  import { line } from "d3-shape";
  import { untrack } from "svelte";
  import { periodDate, periodLabel, value as fmt } from "./format.js";

  let {
    points = [],
    ghosts = [],
    unit = "",
    height = 320,
    axes = true,
    label = "",
    from = null,
    onpick = null,
    delay = 0,
  } = $props();

  let width = $state(640);
  const pad = $derived(axes ? { t: 18, r: 18, b: 30, l: 64 } : { t: 6, r: 4, b: 6, l: 4 });

  const shown = $derived(points.filter((p) => !from || periodDate(p.period) >= from));
  const shownGhosts = $derived(ghosts.filter((g) => !from || periodDate(g.period) >= from));
  const x = $derived(
    scaleUtc()
      .domain(extent(shown, (p) => periodDate(p.period)))
      .range([pad.l, width - pad.r]),
  );
  const y = $derived(
    scaleLinear()
      .domain(extent([...shown, ...shownGhosts].filter((p) => p.value !== null), (p) => p.value))
      .nice()
      .range([height - pad.b, pad.t]),
  );
  // Under four years, label months so the axis does not repeat the same year.
  const short = $derived(x.domain()[1] - x.domain()[0] < 4 * 365 * 86_400_000);
  const path = $derived(
    shown.length
      ? line()
          .defined((p) => p.value !== null)
          .x((p) => x(periodDate(p.period)))
          .y((p) => y(p.value))(shown)
      : "",
  );

  // The print on top, and the one it replaced.
  let current = $state("");
  let previous = $state("");
  $effect(() => {
    const next = path;
    untrack(() => {
      if (next !== current) {
        previous = current;
        current = next;
      }
    });
  });

  let hover = $state(null);
  const byDate = bisector((p) => periodDate(p.period)).center;
  function move(event) {
    if (!axes || !shown.length) return;
    const box = event.currentTarget.getBoundingClientRect();
    const point = shown[byDate(shown, x.invert(event.clientX - box.left))];
    hover = point?.value === null ? null : point;
  }
</script>

<div class="frame" bind:clientWidth={width} style:height="{height}px">
  <svg
    {width}
    {height}
    role="img"
    aria-label={label}
    onpointermove={move}
    onpointerleave={() => (hover = null)}
    onclick={() => hover && onpick?.(hover.period)}
  >
    {#if axes && shown.length}
      {#each y.ticks(4) as tick}
        <line class="grid" x1={pad.l} x2={width - pad.r} y1={y(tick)} y2={y(tick)} />
        <text class="tick num" x={pad.l - 10} y={y(tick)} text-anchor="end" dy="0.32em">
          {fmt(tick, unit)}
        </text>
      {/each}
      {#each x.ticks(width < 520 ? 3 : 6) as tick}
        <text class="tick num" x={x(tick)} y={height - 8} text-anchor="middle">
          {short ? periodLabel(`${tick.getUTCFullYear()}-${String(tick.getUTCMonth() + 1).padStart(2, "0")}`) : tick.getUTCFullYear()}
        </text>
      {/each}
    {/if}

    {#key previous}
      {#if previous}<path class="print old" d={previous} />{/if}
    {/key}
    {#each shownGhosts as g}
      <circle class="ghost" cx={x(periodDate(g.period))} cy={y(g.value)} r="3.5" />
    {/each}
    {#key current}
      <path class="print" d={current} pathLength="1" style:animation-delay="{delay}ms" />
    {/key}

    {#if hover}
      <line class="cross" x1={x(periodDate(hover.period))} x2={x(periodDate(hover.period))} y1={pad.t} y2={height - pad.b} />
      <circle class="dot" cx={x(periodDate(hover.period))} cy={y(hover.value)} r="5" />
    {/if}
  </svg>

  {#if hover}
    <div
      class="tip"
      style:left="{Math.min(x(periodDate(hover.period)) + 14, width - 190)}px"
      style:top="{Math.max(y(hover.value) - 64, 0)}px"
    >
      <span class="eyebrow">{periodLabel(hover.period)}</span>
      <strong class="num">{fmt(hover.value, unit)}</strong>
      {#if onpick}<span class="hint">Click for every version</span>{/if}
    </div>
  {/if}
</div>

<style>
  .frame {
    position: relative;
    width: 100%;
    min-width: 0;
    /* The box sets the chart's width, never the other way round. */
    contain: inline-size;
  }
  svg {
    display: block;
    overflow: visible;
    cursor: crosshair;
  }
  .grid {
    stroke: var(--line);
    stroke-width: 1;
  }
  .tick {
    fill: var(--muted);
    font-size: 11px;
  }
  .print {
    fill: none;
    stroke: var(--safelight);
    stroke-width: 2;
    stroke-linejoin: round;
    stroke-linecap: round;
    stroke-dasharray: 1;
    animation: develop 1.6s var(--ease-out) both;
  }
  .print.old {
    stroke: var(--print-old);
    stroke-width: 1.5;
    stroke-dasharray: none;
    animation: fade 1.6s var(--ease-out) forwards;
  }
  .ghost {
    fill: var(--ink);
    stroke: var(--bone-dim);
    stroke-width: 1.5;
  }
  .cross {
    stroke: var(--bone-dim);
    stroke-dasharray: 2 3;
  }
  .dot {
    fill: var(--safelight);
    stroke: var(--ink);
    stroke-width: 2;
  }
  .tip {
    position: absolute;
    display: grid;
    gap: 2px;
    min-width: 150px;
    padding: 10px 12px;
    background: var(--ink-raised);
    border: 1px solid var(--line);
    pointer-events: none;
  }
  .tip strong {
    font-size: 18px;
  }
  .hint {
    font-size: 12px;
    color: var(--muted);
  }
  @keyframes develop {
    from {
      stroke-dashoffset: 1;
      filter: blur(6px);
      opacity: 0.2;
    }
    60% {
      filter: blur(0);
    }
    to {
      stroke-dashoffset: 0;
      opacity: 1;
    }
  }
  @keyframes fade {
    from {
      opacity: 0.7;
    }
    to {
      opacity: 0;
    }
  }
  :global(html.reduce-motion) .print,
  :global(html.reduce-motion) .print.old {
    animation: none;
  }
  @media (prefers-reduced-motion: reduce) {
    .print,
    .print.old {
      animation: none;
    }
  }
</style>
