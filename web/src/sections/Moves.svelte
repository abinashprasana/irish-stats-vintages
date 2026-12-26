<script>
  // How far first figures end up from where they started.
  import { change } from "../lib/format.js";
  import { nameOf } from "../lib/names.js";

  let { archive, series } = $props();

  // Averages, so always to the same two places.
  const points = (v) => `${v.toFixed(2)} points`;
  const all = $derived(
    series
      .map((s) => ({ s, r: archive.revisions[s.series_id] }))
      .filter((x) => x.r)
      .sort((a, b) => b.r.horizons.length - a.r.horizons.length || b.r.periods_counted - a.r.periods_counted),
  );
  const long = $derived(all.filter((x) => x.r.horizons.length));
  const banded = $derived(all.filter((x) => !x.r.horizons.length && x.r.band));
  const early = $derived(all.filter((x) => x.r.band_status === "insufficient_history"));
  const never = $derived(all.filter((x) => x.r.band_status === "not_comparable"));
  const gdp = $derived(long.find((x) => x.s.series_id === "oecd_gdp_growth"));

  // Growth and unemployment are both in points, so they share a scale and can be compared by eye.
  const top = $derived(Math.max(...long.flatMap((x) => x.r.horizons.map((h) => h.mean_absolute_revision))));
  const reach = (band) => Math.max(Math.abs(band.p10), Math.abs(band.p90)) || 1;
  const widest = $derived(Math.max(...long.map((x) => reach(x.r.band))));
  // The first figure is in the middle.
  const place = (v, scale) => 50 + (v / scale) * 46;
  const list = (names) => new Intl.ListFormat("en-IE").format(names);
</script>

{#snippet range(s, r, scale)}
  <div
    class="range"
    role="img"
    aria-label="Eight in ten ended between {change(r.band.p10, s.unit)} and {change(r.band.p90, s.unit)} from the first figure"
  >
    <span class="ground"></span>
    <span class="spread" style:left="{place(r.band.p10, scale)}%" style:right="{100 - place(r.band.p90, scale)}%"></span>
    <span class="start"></span>
    <span class="middle">first figure</span>
    <span class="end" style:left="0">{change(r.band.p10, s.unit)}</span>
    <span class="end" style:right="0">{change(r.band.p90, s.unit)}</span>
  </div>
{/snippet}

<section id="corrections">
  <h2>How far do first figures move?</h2>
  {#if gdp}
    <p class="lede">
      After a year, Irish GDP growth had moved by
      {points(gdp.r.horizons[0].mean_absolute_revision)} on average.
      {#if Math.abs(gdp.r.horizons[0].t_statistic) < 2}
        The ups and downs nearly cancel out, so first figures don’t lean one way. They’re just early.
      {:else}
        First figures have leaned {gdp.r.horizons[0].mean_revision > 0 ? "low" : "high"}.
      {/if}
    </p>
  {/if}

  <div class="long">
    {#each long as { s, r } (s.series_id)}
      <article>
        <h3>{nameOf(s)}</h3>
        <p class="sub">Average move from the first figure</p>
        <ul class="ages">
          {#each r.horizons as h (h.months)}
            <li>
              <span>{h.months / 12} {h.months === 12 ? "year" : "years"} on</span>
              <span class="stake" style:width="{(h.mean_absolute_revision / top) * 100}%"></span>
              <strong>{points(h.mean_absolute_revision)}</strong>
            </li>
          {/each}
        </ul>
        <p class="sub">Where eight in ten have ended up by now</p>
        {@render range(s, r, widest)}
        <p class="sub">{r.periods_counted} periods, {r.summary.revised_periods} of them corrected.</p>
      </article>
    {/each}
  </div>

  <div class="rest">
    {#each banded as { s, r } (s.series_id)}
      <article>
        <h3>{nameOf(s)}</h3>
        {#if r.band.p10 === r.band.p90}
          <p>Hardly ever moves. {r.summary.revised_periods} of {r.periods_counted} first figures has changed.</p>
        {:else}
          {@render range(s, r, reach(r.band))}
          <p class="sub">{r.periods_counted} periods, {r.summary.revised_periods} of them corrected.</p>
        {/if}
      </article>
    {/each}
    {#each early as { s, r } (s.series_id)}
      <article>
        <h3>{nameOf(s)}</h3>
        <p>
          Too soon to say. {r.periods_counted} of the {r.periods_required} periods it needs so far{r.summary?.revised_periods
            ? `, ${r.summary.revised_periods === r.periods_counted && r.periods_counted > 1 ? "all" : r.summary.revised_periods} corrected`
            : ""}.
        </p>
      </article>
    {/each}
  </div>
  {#if never.length}
    <p class="sub">
      No range is given for {list(never.map((x) => (x.s.series_id === "gdp_constant_prices" ? "the CSO’s GDP" : nameOf(x.s).toLowerCase())))}.
      Their levels are restated every year, which moves every quarter at once.
    </p>
  {/if}
</section>

<style>
  .long,
  .rest {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr));
    gap: 44px clamp(28px, 5vw, 80px);
    margin-top: 48px;
  }
  .rest {
    margin-block: 52px 32px;
  }
  article {
    display: grid;
    gap: 10px;
    align-content: start;
  }
  h3 {
    font: 560 25px/1.15 var(--display);
    letter-spacing: -0.012em;
  }
  .sub {
    font-size: 14px;
    color: var(--lichen);
  }
  .ages {
    list-style: none;
    margin: 0 0 14px;
    padding: 0;
    display: grid;
    gap: 9px;
  }
  .ages li {
    display: grid;
    grid-template-columns: 78px 1fr 92px;
    align-items: center;
    gap: 12px;
    font-size: 15px;
  }
  .ages strong {
    text-align: right;
    white-space: nowrap;
  }
  .stake {
    height: 12px;
    border-radius: 0 6px 6px 0;
    background: linear-gradient(90deg, #7d4b36, var(--asphodel));
  }
  .range {
    position: relative;
    height: 48px;
  }
  .range span {
    position: absolute;
  }
  .ground {
    inset: 9px 0 auto;
    height: 1px;
    background: rgb(246 244 236 / 0.25);
  }
  .spread {
    top: 3px;
    height: 13px;
    border-radius: 6px;
    background: var(--asphodel);
    opacity: 0.85;
  }
  .start {
    left: calc(50% - 1.5px);
    top: -3px;
    width: 3px;
    height: 25px;
    background: var(--heather-light);
  }
  .middle {
    left: 50%;
    bottom: 0;
    translate: -50%;
    font-size: 14px;
    color: var(--heather-light);
  }
  .end {
    bottom: 0;
    font-size: 14px;
  }
  @media (max-width: 700px) {
    .long,
    .rest {
      gap: 34px;
      margin-top: 32px;
    }
    article {
      gap: 8px;
    }
    .ages {
      margin-bottom: 6px;
    }
  }
</style>
