<script>
  // The newest layer: what the sources published in the last seven days.
  import { change, dayLabel, periodLabel, value } from "../lib/format.js";
  import { nameOf } from "../lib/names.js";

  let { archive } = $props();
  const WEEK = 7 * 86_400_000;
  const since = new Date(Date.now() - WEEK).toISOString();

  // One entry for each series and release day, however many figures it touched.
  const releases = $derived.by(() => {
    const known = archive.changes.filter((c) => c.change_type !== "first_held");
    const groups = Map.groupBy(known, (c) => `${c.published_at.slice(0, 10)} ${c.series_id}`);
    return [...groups.values()]
      .map((list) => ({
        series: archive.series.find((s) => s.series_id === list[0].series_id),
        published: list[0].published_at,
        added: list.filter((c) => c.change_type === "new"),
        moved: list
          .filter((c) => c.change_type === "revised")
          .sort((a, b) => Math.abs(b.value - b.previous_value) - Math.abs(a.value - a.previous_value)),
        gone: list.filter((c) => c.change_type === "withdrawn").length,
      }))
      .sort((a, b) => (a.published < b.published ? 1 : -1));
  });
  const fresh = $derived(releases.filter((r) => r.published >= since));
  const shown = $derived(fresh.length ? fresh : releases.slice(0, 3));
</script>

<section id="this-week">
  <h2>This week's layer</h2>
  {#if fresh.length}
    <p class="lede">What the sources have published in the last seven days.</p>
  {:else}
    <p class="lede">
      Nothing changed this week. That happens.{shown.length ? " Here's what settled last." : ""}
    </p>
  {/if}

  <ul>
    {#each shown as r (r.published + r.series.series_id)}
      <li>
        <p class="when">{dayLabel(r.published)}</p>
        <div>
          <h3>{nameOf(r.series)}</h3>
          {#each r.added as c (c.period)}
            <p>{periodLabel(c.period)} came out at <strong>{value(c.value, c.unit)}</strong>.</p>
          {/each}
          {#if r.moved.length}
            {@const c = r.moved[0]}
            <p>
              {#if r.moved.length === 1}
                {periodLabel(c.period)} was corrected from
              {:else}
                {r.moved.length} earlier figures were corrected. The biggest was {periodLabel(c.period)}, from
              {/if}
              <span class="was">{value(c.previous_value, c.unit, true)}</span> to
              <strong>{value(c.value, c.unit, true)}</strong>
              ({change(c.value - c.previous_value, c.unit)}).
            </p>
          {/if}
          {#if r.gone}<p>{r.gone} {r.gone === 1 ? "figure was" : "figures were"} withdrawn.</p>{/if}
        </div>
      </li>
    {/each}
  </ul>
  <p class="more">
    <a href="https://github.com/abinashprasana/irish-stats-vintages/tree/main/feed">Every weekly list since November 2026</a>
  </p>
</section>

<style>
  ul {
    list-style: none;
    margin: 40px 0 0;
    padding: 0;
  }
  li {
    display: grid;
    grid-template-columns: 150px minmax(0, 1fr);
    gap: 8px 32px;
    padding: 24px 0;
    border-top: 1px solid rgb(246 244 236 / 0.16);
  }
  .when {
    color: var(--lichen);
  }
  h3 {
    margin-bottom: 6px;
    font: 560 25px/1.15 var(--display);
  }
  strong {
    color: var(--asphodel);
  }
  .was {
    color: var(--heather-light);
    font-weight: 600;
  }
  .more {
    margin-top: 12px;
  }
  @media (max-width: 700px) {
    li {
      grid-template-columns: minmax(0, 1fr);
    }
  }
</style>
