<script>
  import { get } from "../lib/api.svelte.js";
  import { shortTitle, value } from "../lib/format.js";

  let { series = [] } = $props();
  let boards = $state({});

  $effect(() => {
    for (const s of series) {
      get(`/series/${s.series_id}/revisions`).then((r) => (boards[s.series_id] = r));
    }
  });
</script>

<section id="revisions">
  <div class="head reveal">
    <p class="eyebrow">Revisions</p>
    <h2>How far do first figures move?</h2>
    <p class="intro">
      Each series gets a revision band once eight of its periods have a first release this
      archive saw and a later release since. Eight is a design choice, not a statistical rule.
      Until then the honest answer is that there is not enough history.
    </p>
  </div>

  <ul class="board">
    {#each series as s (s.series_id)}
      {@const b = boards[s.series_id]}
      <li class="reveal">
        <span class="name">{shortTitle(s.title)}</span>
        {#if b}
          <div
            class="meter"
            role="meter"
            aria-valuemin="0"
            aria-valuemax={b.periods_required}
            aria-valuenow={Math.min(b.periods_counted, b.periods_required)}
            aria-label="Periods counted"
          >
            <span style:width="{Math.min(100, (b.periods_counted / b.periods_required) * 100)}%"></span>
          </div>
          <span class="num count">{b.periods_counted} of {b.periods_required} periods</span>
          {#if b.band}
            <span class="band num">
              Typical revision {value(b.band.p50, s.unit)}, from {value(b.band.p10, s.unit)} to
              {value(b.band.p90, s.unit)}
            </span>
          {:else}
            <span class="wait">Not enough history yet.</span>
          {/if}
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
  .intro {
    color: var(--bone-dim);
    max-width: 60ch;
  }
  .board {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 250px), 1fr));
  }
  /* Each tile draws its own border, so an empty slot in the last row stays empty. */
  li {
    border: 1px solid var(--line);
    margin: 0 -1px -1px 0;
    padding: 20px;
    display: grid;
    gap: 10px;
    align-content: start;
  }
  .name {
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
  .count {
    font-size: 13px;
    color: var(--bone-dim);
  }
  .wait {
    font-size: 13px;
    color: var(--muted);
  }
  .band {
    font-size: 13px;
  }
</style>
