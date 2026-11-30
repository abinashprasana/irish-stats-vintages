<script>
  // Pick a series and a date. The chart shows what the API says was known by the end of
  // that day. Older versions still known then sit behind as faint rings.
  import { untrack } from "svelte";
  import { get } from "../lib/api.svelte.js";
  import { dayLabel, isoDay, periodLabel, shortTitle, unitLabel, value } from "../lib/format.js";
  import Line from "../lib/Line.svelte";
  import { reduced } from "../lib/motion.js";
  import { selection } from "../lib/selection.svelte.js";

  let { series = [] } = $props();

  let chosen = $state(null);
  let history = $state([]);
  let index = $state(0);
  let answer = $state(null);
  let picked = $state(null);
  let span = $state("all");

  const entry = $derived(series.find((s) => s.series_id === chosen) ?? series[0]);
  $effect(() => {
    if (!chosen && series.length) chosen = series[0].series_id;
  });
  // Another section can send the reader here with a series chosen.
  $effect(() => {
    if (selection.series && selection.series !== untrack(() => chosen)) {
      chosen = selection.series;
      playing = false;
    }
  });

  // Replay: step through every date in order, waiting for each answer before moving on.
  let playing = $state(false);
  async function replay() {
    if (playing) {
      playing = false;
      return;
    }
    playing = true;
    const id = chosen;
    for (let i = index >= days.length - 1 ? 0 : index; i < days.length; i++) {
      if (!playing || chosen !== id) break;
      index = i;
      await get(`/series/${id}/asof?date=${days[i]}`);
      await new Promise((resolve) => setTimeout(resolve, reduced ? 120 : 420));
    }
    playing = false;
  }

  // The days on which something about this series became known, plus today.
  const days = $derived([
    ...new Set([...history.map((row) => isoDay(row.published_at)), isoDay(Date.now())]),
  ].sort());
  const day = $derived(days[Math.min(index, days.length - 1)]);

  $effect(() => {
    const id = chosen;
    if (!id) return;
    history = [];
    answer = null;
    picked = null;
    get(`/series/${id}/history`).then((h) => {
      if (chosen !== id) return;
      history = h.vintages;
      // Start at the newest date. A slider can only hold a real position, so not Infinity.
      index = days.length - 1;
    });
  });

  // Ask the API, a moment after the scrubber settles.
  $effect(() => {
    const id = chosen;
    const d = day;
    if (!id || !d || !history.length) return;
    const wait = setTimeout(() => {
      get(`/series/${id}/asof?date=${d}`).then((a) => {
        if (chosen === id && day === d) answer = a;
      });
    }, 160);
    return () => clearTimeout(wait);
  });

  const cutoff = $derived(day ? Date.parse(`${day}T23:59:59.999Z`) : 0);
  const knownRows = $derived(history.filter((row) => Date.parse(row.published_at) <= cutoff));
  // Every version known by then except the newest one for its period, for the latest 36 periods
  // shown. Further back the rings would merge into a cloud.
  const ghosts = $derived.by(() => {
    const newest = new Map(knownRows.map((row) => [row.period, row]));
    const recent = new Set([...newest.keys()].sort().slice(-36));
    return knownRows.filter((row) => recent.has(row.period) && newest.get(row.period) !== row);
  });
  const from = $derived(
    span === "all" ? null : new Date(Date.UTC(new Date().getUTCFullYear() - (span === "10" ? 10 : 2), 0, 1)),
  );
  const pickedRows = $derived(history.filter((row) => row.period === picked));
  const tableRows = $derived((answer?.observations ?? []).slice(-24).reverse());
</script>

<section id="time-machine">
  <div class="head reveal">
    <p class="eyebrow">The archive</p>
    <h2>Time machine</h2>
    <p class="intro">
      Choose a series, then drag the date. The chart shows only what had been published by the
      end of that day.
    </p>
  </div>

  <div class="picker" role="radiogroup" aria-label="Series">
    {#each series as s (s.series_id)}
      <button
        role="radio"
        aria-checked={s.series_id === chosen}
        class:on={s.series_id === chosen}
        onclick={() => {
          chosen = selection.series = s.series_id;
          playing = false;
        }}
      >
        {shortTitle(s.title)}
      </button>
    {/each}
  </div>

  {#if entry}
    <div class="desk">
      <div class="controls">
        <label class="scrub">
          <span class="eyebrow">Known by the end of</span>
          <strong class="num date">{day ? dayLabel(day) : "loading"}</strong>
          <input
            type="range"
            min="0"
            max={Math.max(days.length - 1, 0)}
            step="1"
            bind:value={index}
            disabled={days.length < 2}
            aria-valuetext={day ? dayLabel(day) : ""}
          />
          <span class="ends num">
            <span>{days[0] ? dayLabel(days[0]) : ""}</span>
            <span>{days.length} date{days.length === 1 ? "" : "s"} with something new</span>
          </span>
        </label>
        <button class="replay" onclick={replay} disabled={days.length < 2} aria-pressed={playing}>
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
            {#if playing}
              <rect x="1" y="1" width="3.5" height="10" /><rect x="7.5" y="1" width="3.5" height="10" />
            {:else}
              <path d="M2 1 L11 6 L2 11 Z" />
            {/if}
          </svg>
          {playing ? "Pause" : "Replay every edition"}
        </button>
        <div class="spans" role="group" aria-label="Time range">
          {#each [["all", "All"], ["10", "10 years"], ["2", "2 years"]] as [key, text]}
            <button class:on={span === key} aria-pressed={span === key} onclick={() => (span = key)}>{text}</button>
          {/each}
        </div>
      </div>

      <div class="plate">
        <p class="title">
          {entry.title}
          <span class="unit">{unitLabel(entry.unit)}</span>
        </p>
        {#if answer?.observations.length}
          <Line
            points={answer.observations}
            {ghosts}
            unit={entry.unit}
            {from}
            height={360}
            label="{entry.title}, as known on {dayLabel(day)}"
            onpick={(period) => (picked = period)}
          />
        {:else}
          <div class="empty">
            {answer ? "Nothing about this series had been published by this date." : "Developing…"}
          </div>
        {/if}
        {#if answer?.note}<p class="note">{answer.note}</p>{/if}
        <p class="legend">
          <span><span class="key now"></span> as known on this date</span>
          <span>
            <span class="key old"></span>
            {ghosts.length.toLocaleString("en-IE")} earlier {ghosts.length === 1 ? "version" : "versions"}
            known by then, for the latest 36 periods
          </span>
        </p>
      </div>

      {#if picked}
        <aside class="versions" aria-live="polite">
          <p class="eyebrow">Every version of {periodLabel(picked)}</p>
          <ol>
            {#each pickedRows as row}
              {@const later = Date.parse(row.published_at) > cutoff}
              <li class:later>
                <span class="num">{value(row.value, entry.unit)}</span>
                <span>published {dayLabel(row.published_at)}{later ? ", not yet known on this date" : ""}</span>
              </li>
            {/each}
          </ol>
          {#if pickedRows.length === 1}
            <p class="note">One version so far. A second appears here if the source revises it.</p>
          {/if}
        </aside>
      {/if}

      <details>
        <summary>Show the latest 24 periods as a table</summary>
        <table>
          <thead><tr><th>Period</th><th>Value</th><th>Published</th></tr></thead>
          <tbody>
            {#each tableRows as row}
              <tr><td>{periodLabel(row.period)}</td><td class="num">{value(row.value, entry.unit)}</td><td>{dayLabel(row.published_at)}</td></tr>
            {/each}
          </tbody>
        </table>
      </details>
    </div>
  {/if}
</section>

<style>
  .head {
    display: grid;
    gap: 14px;
    margin-bottom: 36px;
  }
  h2 {
    font-size: clamp(40px, 5.6vw, 84px);
  }
  .intro {
    color: var(--bone-dim);
    max-width: 52ch;
  }
  .picker,
  .spans {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .picker {
    margin-bottom: 28px;
  }
  .picker button,
  .spans button {
    font: 500 14px/1 var(--display);
    color: var(--bone-dim);
    background: transparent;
    border: 1px solid var(--line);
    padding: 10px 14px;
    cursor: pointer;
    transition: border-color 160ms var(--ease-out), color 160ms var(--ease-out);
  }
  .picker button:hover,
  .spans button:hover {
    border-color: var(--bone-dim);
    color: var(--bone);
  }
  .picker button.on,
  .spans button.on {
    border-color: var(--safelight);
    color: var(--bone);
    box-shadow: inset 0 -2px 0 var(--safelight);
  }
  .replay {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font: 600 14px/1 var(--display);
    color: var(--ink);
    background: var(--safelight);
    border: 1px solid var(--safelight);
    padding: 11px 16px;
    cursor: pointer;
  }
  .replay svg {
    fill: currentColor;
  }
  .replay[aria-pressed="true"] {
    background: transparent;
    color: var(--bone);
  }
  .replay:disabled {
    opacity: 0.4;
    cursor: default;
  }
  .desk {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 24px;
  }
  .controls {
    display: flex;
    flex-wrap: wrap;
    align-items: end;
    justify-content: space-between;
    gap: 24px;
  }
  .scrub {
    display: grid;
    gap: 6px;
    flex: 1 1 420px;
    max-width: 640px;
  }
  .date {
    font-size: clamp(28px, 3vw, 44px);
    font-weight: 500;
  }
  input[type="range"] {
    width: 100%;
    accent-color: var(--safelight);
    height: 28px;
  }
  .ends {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
  }
  .plate {
    border: 1px solid var(--line);
    background: var(--ink-raised);
    padding: clamp(16px, 2.4vw, 32px);
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
  }
  .title {
    font-size: 15px;
    color: var(--bone-dim);
  }
  .unit {
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    margin-left: 8px;
  }
  .empty {
    height: 360px;
    display: grid;
    place-items: center;
    color: var(--muted);
  }
  .note {
    font-size: 14px;
    color: var(--bone-dim);
    border-left: 2px solid var(--safelight);
    padding-left: 12px;
    max-width: 70ch;
  }
  .legend {
    font-size: 13px;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 24px;
  }
  .key {
    display: inline-block;
    vertical-align: middle;
    margin-right: 6px;
    width: 18px;
    height: 2px;
    background: var(--safelight);
  }
  .key.old {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: transparent;
    border: 1.5px solid var(--bone-dim);
  }
  .versions ol {
    list-style: none;
    margin: 10px 0 0;
    padding: 0;
    display: grid;
    gap: 6px;
  }
  .versions li {
    display: flex;
    gap: 16px;
    color: var(--bone-dim);
  }
  .versions li .num {
    color: var(--bone);
    min-width: 8ch;
  }
  .versions li.later {
    opacity: 0.45;
  }
  details summary {
    cursor: pointer;
    color: var(--bone-dim);
  }
  table {
    margin-top: 12px;
    border-collapse: collapse;
    font-size: 14px;
  }
  th,
  td {
    text-align: left;
    padding: 6px 18px 6px 0;
    border-bottom: 1px solid var(--line);
  }
  th {
    color: var(--muted);
    font-weight: 500;
  }
</style>
