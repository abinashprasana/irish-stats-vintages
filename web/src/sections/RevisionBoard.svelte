<script>
  import { get } from "../lib/api.svelte.js";
  import { change, dayLabel, shortTitle } from "../lib/format.js";

  let { series = [] } = $props();
  let boards = $state({});

  $effect(() => {
    for (const s of series) {
      get(`/series/${s.series_id}/revisions`).then((r) => (boards[s.series_id] = r));
    }
  });

  const sourced = $derived(series.filter((s) => s.data_status === "source_history"));
  const captured = $derived(series.filter((s) => s.data_status !== "source_history"));

  // Where a series' history comes from, in a few words.
  function origin(s) {
    const status = s.data_status ?? "";
    if (status === "source_history") return "Every OECD edition since 2015";
    if (status.startsWith("archived_since: "))
      return `Internet Archive copies since ${dayLabel(status.slice(16))}, then daily capture`;
    if (status.startsWith("observed_since: ")) {
      const since = dayLabel(status.slice(16));
      return s.source === "ecb" ? `ECB validity dates until 10 Dec 2026, then daily capture` : `Daily capture since ${since}`;
    }
    return "";
  }

  // Each band sits on its own scale, from its widest edge, with zero marked.
  function scale(band) {
    const reach = Math.max(Math.abs(band.p10), Math.abs(band.p90)) || 1;
    return (v) => 50 + (v / reach) * 46;
  }
</script>

{#snippet tile(s)}
  {@const b = boards[s.series_id]}
  <li class="reveal">
    <span class="name">{shortTitle(s.title)}</span>
    <span class="origin">{origin(s)}</span>
    {#if !b}
      <span class="wait">Developing…</span>
    {:else if b.band_status === "not_comparable"}
      <p class="reason">{b.reason}</p>
    {:else if b.band}
      {@const x = scale(b.band)}
      <svg class="range" viewBox="0 0 100 24" preserveAspectRatio="none" role="img"
        aria-label="Most revisions between {change(b.band.p10, s.unit)} and {change(b.band.p90, s.unit)}, median {change(b.band.p50, s.unit)}">
        <line class="zero" x1="50" x2="50" y1="2" y2="22" />
        {#if b.band.p90 - b.band.p10 > 0}
          <rect class="spread" x={x(b.band.p10)} y="8" width={x(b.band.p90) - x(b.band.p10)} height="8" />
        {/if}
        <line class="median" x1={x(b.band.p50)} x2={x(b.band.p50)} y1="4" y2="20" />
      </svg>
      <dl>
        <div>
          <dt>Most revisions</dt>
          <dd class="num">
            {b.band.p10 === b.band.p90 ? `all ${change(b.band.p50, s.unit)}` : `${change(b.band.p10, s.unit)} to ${change(b.band.p90, s.unit)}`}
          </dd>
        </div>
        <div><dt>Median</dt><dd class="num">{change(b.band.p50, s.unit)}</dd></div>
        <div><dt>Average size</dt><dd class="num">{change(b.summary.mean_absolute_revision, s.unit).replace("+", "")}</dd></div>
        <div><dt>Periods counted</dt><dd class="num">{b.periods_counted}, {b.summary.revised_periods} revised</dd></div>
      </dl>
    {:else if b.summary}
      <div class="meter" role="meter" aria-valuemin="0" aria-valuemax={b.periods_required}
        aria-valuenow={b.periods_counted} aria-label="Periods counted">
        <span style:width="{(b.periods_counted / b.periods_required) * 100}%"></span>
      </div>
      <dl>
        <div><dt>So far</dt><dd class="num">{b.periods_counted} of {b.periods_required} periods</dd></div>
        <div><dt>Average size</dt><dd class="num">{change(b.summary.mean_absolute_revision, s.unit).replace("+", "")}</dd></div>
      </dl>
      <p class="reason">Too few periods for a band yet.</p>
    {:else}
      <div class="meter" role="meter" aria-valuemin="0" aria-valuemax={b.periods_required}
        aria-valuenow="0" aria-label="Periods counted"><span style:width="0%"></span></div>
      <p class="reason">
        No earlier release is on record yet. A period counts once its first release is captured and
        the source publishes again.
      </p>
    {/if}
  </li>
{/snippet}

<section id="revisions">
  <div class="head reveal">
    <p class="eyebrow">Revisions</p>
    <h2>How far do first figures move?</h2>
    <p class="intro">
      For each period whose first release is on record, the latest value minus the first one. A
      period's first release is the one where it was the newest period. The band shows where most
      revisions fell, from the 10th to the 90th percentile, with the median marked. It is given
      once eight periods qualify. Eight is a design choice, not a statistical rule.
    </p>
  </div>

  <h3>From the source's own history</h3>
  <ul class="board">
    {#each sourced as s (s.series_id)}{@render tile(s)}{/each}
  </ul>

  <h3>From archived copies, validity dates and daily capture</h3>
  <p class="note">
    The CSO serves only its latest figures. Earlier releases come from copies of the CSO's own API
    answers that the Internet Archive happened to save, each carrying the CSO's release time. Until
    10 December 2026 the ECB gave the date each value took effect; since then its values are dated
    when they are captured.
  </p>
  <ul class="board">
    {#each captured as s (s.series_id)}{@render tile(s)}{/each}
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
    max-width: 68ch;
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
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 290px), 1fr));
  }
  .board:last-child {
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
  .origin {
    font-family: var(--mono);
    font-size: 11.5px;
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
  .reason,
  .wait {
    font-size: 13px;
    color: var(--bone-dim);
    line-height: 1.45;
  }
</style>
