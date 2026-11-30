<script>
  import { get } from "../lib/api.svelte.js";
  import { dayLabel, isoDay, periodLabel, shortTitle, value } from "../lib/format.js";

  let { catalogue = [] } = $props();

  const since = isoDay(Date.now() - 7 * 86_400_000);
  let feed = $state(null);
  get(`/feed/changes?since=${since}`).then((f) => (feed = f));

  const title = (id) => shortTitle(catalogue.find((s) => s.series_id === id)?.title ?? id);
  const SHOWN = 12;
  const changes = $derived((feed?.changes ?? []).filter((c) => c.change_type !== "first_held"));
  const recent = $derived(changes.slice(-SHOWN).reverse());
  const filled = $derived((feed?.changes ?? []).length - changes.length);
</script>

<section id="this-week">
  <div class="cols">
    <div class="head reveal">
      <p class="eyebrow">Since {dayLabel(since)}</p>
      <h2>What changed this week</h2>
    </div>

    <div class="feed">
      {#if !feed}
        <p class="quiet">Developing…</p>
      {:else}
        {#if recent.length}
          <ol class="changes">
            {#each recent as c}
              <li>
                <span class="kind kind-{c.change_type}">{c.change_type.replace("_", " ")}</span>
                <span>{title(c.series_id)}, {periodLabel(c.period)}</span>
                <span class="num">
                  {#if c.change_type === "revised"}{value(c.previous_value, c.unit)}&nbsp;→&nbsp;{/if}{value(c.value, c.unit)}
                </span>
                <span class="when">
                  published {dayLabel(c.published_at)}{#if c.change_type === "revised" && c.previous_published_at},
                    compared with the version held since {dayLabel(c.previous_published_at)}{/if}
                </span>
              </li>
            {/each}
          </ol>
          {#if changes.length > SHOWN}
            <p class="started">
              Showing the latest {SHOWN} of {changes.length}. The API and the weekly feed list all.
            </p>
          {/if}
        {:else}
          <p class="quiet">No published figure changed in the last seven days.</p>
        {/if}

        {#if filled}
          <p class="started">
            {filled} earlier {filled === 1 ? "period was" : "periods were"} held here for the first
            time. They were published in releases this archive has no copy of, so they are not
            counted as change.
          </p>
        {/if}

        {#if feed.first_captured.length}
          <p class="started">
            Record started this week for {feed.first_captured.length} series. A first capture is
            the start of a record, so it is not counted as change.
          </p>
        {/if}

        <h3>Retired and replaced</h3>
        <ul class="churn">
          {#each feed.retired_or_replaced as s}
            <li>
              <span class="kind">{s.status}</span>
              <div>
                <strong>{s.title}</strong>
                {#if s.replaced_by}<span class="quiet"> by {title(s.replaced_by)}</span>{/if}
                <p>{s.why}</p>
              </div>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
  </div>
</section>

<style>
  .cols {
    display: grid;
    grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
    gap: clamp(32px, 6vw, 96px);
  }
  .head {
    display: grid;
    gap: 14px;
    align-content: start;
  }
  h2 {
    font-size: clamp(36px, 4.6vw, 68px);
  }
  h3 {
    font-size: 20px;
    margin: 40px 0 16px;
  }
  .feed {
    display: grid;
    align-content: start;
  }
  .quiet {
    color: var(--muted);
  }
  .changes,
  .churn {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 1px;
    background: var(--line);
    border: 1px solid var(--line);
  }
  .changes li,
  .churn li {
    background: var(--ink);
    padding: 14px 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 6px 16px;
    align-items: baseline;
  }
  .kind {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    min-width: 9ch;
  }
  .kind-revised,
  .kind-withdrawn {
    color: var(--safelight);
  }
  .when {
    color: var(--muted);
    font-size: 13px;
  }
  .started {
    margin-top: 16px;
    color: var(--bone-dim);
    font-size: 15px;
    max-width: 56ch;
  }
  .churn div {
    display: grid;
    gap: 4px;
    flex: 1 1 300px;
  }
  .churn p {
    color: var(--bone-dim);
    font-size: 14px;
  }
  @media (max-width: 900px) {
    .cols {
      grid-template-columns: 1fr;
    }
  }
</style>
