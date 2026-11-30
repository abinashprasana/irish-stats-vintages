<script>
  import { get } from "../lib/api.svelte.js";
  import { count } from "../lib/count.js";
  import { dayLabel, daysRunning, isoDay, periodLabel, shortTitle, value } from "../lib/format.js";
  import Line from "../lib/Line.svelte";
  import Mark from "../lib/Mark.svelte";
  import { open } from "../lib/selection.svelte.js";

  let { series = [] } = $props();

  const today = isoDay(Date.now());
  const decade = new Date(Date.UTC(new Date().getUTCFullYear() - 10, 0, 1));

  let health = $state(null);
  let prints = $state({});
  get("/summary").then((h) => (health = h));

  $effect(() => {
    for (const s of series) {
      get(`/series/${s.series_id}/asof?date=${today}`).then(
        (answer) => (prints[s.series_id] = answer.observations),
      );
    }
  });

  const days = $derived(health?.first_capture ? daysRunning(health.first_capture) : 0);
  const latest = (points) => points?.findLast((p) => p.value !== null);
</script>

<header class="hero">
  <div class="copy">
    <Mark size={56} />
    <p class="eyebrow">Irish economic statistics, version by version</p>
    <h1>What did Ireland know, and&nbsp;when?</h1>
    <p class="lede">
      Official figures get revised, and the latest download hides what was published before.
      Vintage keeps the versions of Irish statistics it can find: the OECD's monthly editions,
      CSO tables saved by the Internet Archive, and its own daily captures of the CSO and ECB.
      So you can see the numbers as they stood.
    </p>
    <div class="actions">
      <a class="button" href="#time-machine">Open the archive</a>
      <a class="button quiet" href="#two-clocks">How it works</a>
    </div>

    {#if health}
      <dl class="stats">
        <div><dt>series captured</dt><dd class="num" use:count={series.length}></dd></div>
        <div><dt>values held</dt><dd class="num" use:count={health.observations}></dd></div>
        {#if health.first_capture}
          <div>
            <dt>days of daily capture, since {dayLabel(health.first_capture)}</dt>
            <dd class="num" use:count={days}></dd>
          </div>
        {/if}
        <div>
          <dt>periods revised at least once</dt>
          <dd class="num" use:count={health.revised_periods}></dd>
        </div>
      </dl>
    {/if}
  </div>

  <ul class="contact-sheet" aria-label="The series in the archive, last ten years">
    {#each series.slice(0, 8) as s, i (s.series_id)}
      {@const points = prints[s.series_id]}
      {@const last = latest(points)}
      <li>
        <a
          class="frame"
          href="#time-machine"
          aria-label="Open {shortTitle(s.title)} in the archive"
          onclick={(event) => {
            event.preventDefault();
            open(s.series_id);
          }}
        >
        <span class="name">{shortTitle(s.title)}</span>
        {#if points}
          <Line
            {points}
            unit={s.unit}
            height={64}
            axes={false}
            from={decade}
            delay={i * 140}
            label="{shortTitle(s.title)}, last ten years"
          />
          {#if last}
            <span class="last num">{value(last.value, s.unit)} <small>{periodLabel(last.period)}</small></span>
          {/if}
        {:else}
          <span class="developing" aria-hidden="true"></span>
        {/if}
        </a>
      </li>
    {/each}
  </ul>
</header>

<style>
  .hero {
    min-height: 100svh;
    display: grid;
    grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr);
    gap: clamp(32px, 5vw, 80px);
    align-items: center;
    padding: 112px var(--gutter) 64px;
  }
  .copy {
    display: grid;
    gap: 24px;
    max-width: 720px;
  }
  h1 {
    font-size: clamp(44px, 7.2vw, 108px);
  }
  .lede {
    font-size: clamp(17px, 1.4vw, 20px);
    color: var(--bone-dim);
    max-width: 54ch;
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
  }
  .stats {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 20px;
    margin: 12px 0 0;
    padding-top: 20px;
    border-top: 1px solid var(--line);
  }
  .stats div {
    display: flex;
    flex-direction: column-reverse;
    gap: 4px;
  }
  dt {
    font-size: 13px;
    color: var(--muted);
    line-height: 1.35;
  }
  dd {
    margin: 0;
    font-size: clamp(26px, 2.6vw, 38px);
    font-weight: 500;
  }
  .contact-sheet {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1px;
    background: var(--line);
    border: 1px solid var(--line);
  }
  .contact-sheet li {
    display: grid;
  }
  .frame {
    color: inherit;
    text-decoration: none;
    transition: background 200ms var(--ease-out);
    display: grid;
    gap: 8px;
    padding: 16px;
    background: var(--ink);
    min-height: 140px;
  }
  .frame:hover {
    background: var(--ink-raised);
  }
  .frame:hover .name {
    color: var(--bone);
  }
  .name {
    font-size: 13px;
    color: var(--bone-dim);
    line-height: 1.3;
  }
  .last {
    font-size: 15px;
  }
  .last small {
    color: var(--muted);
    font-size: 11px;
    margin-left: 6px;
  }
  .developing {
    height: 64px;
    background: linear-gradient(90deg, transparent, var(--safelight-glow), transparent);
    background-size: 200% 100%;
    animation: wash 2.4s ease-in-out infinite;
    opacity: 0.4;
  }
  @keyframes wash {
    to {
      background-position: -200% 0;
    }
  }
  @media (max-width: 900px) {
    .hero {
      grid-template-columns: 1fr;
      padding-top: 96px;
    }
    .stats {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }
  @media (max-width: 420px) {
    .frame {
      padding: 12px;
      min-height: 120px;
    }
  }
</style>
