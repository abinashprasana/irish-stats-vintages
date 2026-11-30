<script>
  import { get } from "../lib/api.svelte.js";
  import { change, shortTitle } from "../lib/format.js";

  let { series = [] } = $props();
  let boards = $state({});

  $effect(() => {
    for (const s of series) {
      get(`/series/${s.series_id}/revisions`).then((r) => (boards[s.series_id] = r));
    }
  });

  const sourced = $derived(series.filter((s) => s.data_status === "source_history"));
  const building = $derived(series.filter((s) => s.data_status !== "source_history"));

  // Each band sits on its own scale, from its widest edge, with zero marked.
  function scale(band) {
    const reach = Math.max(Math.abs(band.p10), Math.abs(band.p90)) || 1;
    return (v) => 50 + (v / reach) * 46;
  }
</script>

<section id="revisions">
  <div class="head reveal">
    <p class="eyebrow">Revisions</p>
    <h2>How far do first figures move?</h2>
    <p class="intro">
      For each period whose first release is on record, the latest value minus the first one.
      The band shows where most of those revisions fell: from the 10th to the 90th percentile,
      with the median marked. A band is only given once eight periods qualify. Eight is a design
      choice, not a statistical rule.
    </p>
  </div>

  <h3>Revisions on record, from every OECD edition</h3>
  <ul class="board">
    {#each sourced as s (s.series_id)}
      {@const b = boards[s.series_id]}
      <li class="reveal">
        <span class="name">{shortTitle(s.title)}</span>
        <span class="unit">{s.unit}</span>
        {#if b?.band}
          {@const x = scale(b.band)}
          <svg class="range" viewBox="0 0 100 24" preserveAspectRatio="none" role="img"
            aria-label="Most revisions between {change(b.band.p10, s.unit)} and {change(b.band.p90, s.unit)}, median {change(b.band.p50, s.unit)}">
            <line class="zero" x1="50" x2="50" y1="2" y2="22" />
            <rect class="spread" x={x(b.band.p10)} y="8" width={x(b.band.p90) - x(b.band.p10)} height="8" />
            <line class="median" x1={x(b.band.p50)} x2={x(b.band.p50)} y1="4" y2="20" />
          </svg>
          <dl>
            <div><dt>Most revisions</dt><dd class="num">{change(b.band.p10, s.unit)} to {change(b.band.p90, s.unit)}</dd></div>
            <div><dt>Median</dt><dd class="num">{change(b.band.p50, s.unit)}</dd></div>
            <div><dt>Average size</dt><dd class="num">{change(b.summary.mean_absolute_revision, s.unit).replace("+", "")}</dd></div>
            <div><dt>Periods counted</dt><dd class="num">{b.periods_counted}, {b.summary.revised_periods} revised</dd></div>
          </dl>
        {:else if b}
          <span class="wait">{b.periods_counted} of {b.periods_required} periods. Not enough history yet.</span>
        {/if}
      </li>
    {/each}
  </ul>

  <h3>Building history, captured daily since the first run</h3>
  <p class="note">
    The CSO and ECB serve only their latest figures, so these series' past versions start at this
    archive's first capture. A period counts once its first release is captured and a later one
    follows.
  </p>
  <ul class="board slim">
    {#each building as s (s.series_id)}
      {@const b = boards[s.series_id]}
      <li class="reveal">
        <span class="name">{shortTitle(s.title)}</span>
        {#if b}
          <div class="meter" role="meter" aria-valuemin="0" aria-valuemax={b.periods_required}
            aria-valuenow={Math.min(b.periods_counted, b.periods_required)} aria-label="Periods counted">
            <span style:width="{Math.min(100, (b.periods_counted / b.periods_required) * 100)}%"></span>
          </div>
          <span class="count num">{b.periods_counted} of {b.periods_required} periods</span>
        {/if}
      </li>
    {/each}
  </ul>
</section>

<style>
  .head {
    display: grid;
    gap: 14px;
    margin-bottom: 40px;
  }
  h2 {
    font-size: clamp(36px, 4.6vw, 68px);
    max-width: 16ch;
  }
  h3 {
    font-size: 19px;
    margin: 0 0 16px;
  }
  .intro,
  .note {
    color: var(--bone-dim);
    max-width: 66ch;
  }
  .note {
    font-size: 15px;
    margin: -6px 0 16px;
  }
  .board {
    list-style: none;
    margin: 0 0 56px;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr));
  }
  .board.slim {
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 220px), 1fr));
    margin-bottom: 0;
  }
  /* Each tile draws its own border, so an empty slot in the last row stays empty. */
  li {
    border: 1px solid var(--line);
    margin: 0 -1px -1px 0;
    padding: 22px;
    display: grid;
    gap: 12px;
    align-content: start;
  }
  .name {
    font-size: 16px;
  }
  .unit {
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    margin-top: -8px;
  }
  .range {
    width: 100%;
    height: 28px;
  }
  .zero {
    stroke: var(--muted);
    stroke-width: 0.4;
    stroke-dasharray: 1 1;
  }
  .spread {
    fill: var(--safelight);
    opacity: 0.35;
  }
  .median {
    stroke: var(--safelight);
    stroke-width: 1.2;
  }
  dl {
    margin: 0;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px 16px;
  }
  /* The range reads as one phrase, so it gets the full width. */
  dl > div:first-child {
    grid-column: 1 / -1;
  }
  dt {
    font-size: 12px;
    color: var(--muted);
  }
  dd {
    margin: 2px 0 0;
    font-size: 15px;
  }
  .meter {
    height: 6px;
    background: var(--line);
  }
  .meter span {
    display: block;
    height: 100%;
    background: var(--safelight);
  }
  .count,
  .wait {
    font-size: 13px;
    color: var(--bone-dim);
  }
</style>
