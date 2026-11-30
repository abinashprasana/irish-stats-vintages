<script>
  import { connection, get } from "./lib/api.svelte.js";
  import Mark from "./lib/Mark.svelte";
  import "./lib/motion.js";
  import Hero from "./sections/Hero.svelte";
  import Method from "./sections/Method.svelte";
  import RevisionBoard from "./sections/RevisionBoard.svelte";
  import Spotlight from "./sections/Spotlight.svelte";
  import ThisWeek from "./sections/ThisWeek.svelte";
  import TimeMachine from "./sections/TimeMachine.svelte";
  import TwoClocks from "./sections/TwoClocks.svelte";

  let catalogue = $state([]);
  let health = $state(null);
  let replays = $state(0);
  get("/series").then((all) => (catalogue = all));
  get("/summary").then((h) => (health = h));

  // Series whose source supplies its own past versions come first: they have revisions to show.
  const active = $derived(
    catalogue
      .filter((s) => s.status === "active")
      .sort((a, b) => (b.data_status === "source_history") - (a.data_status === "source_history")),
  );
</script>

<div class="progress" aria-hidden="true"></div>

<nav>
  <a
    class="mark"
    href="#top"
    aria-label="Vintage, back to top"
    onpointerenter={() => replays++}
    onfocus={() => replays++}
  >
    <Mark size={24} play={replays > 0} run={replays} />
    Vintage
  </a>
  <div class="links">
    <a href="#time-machine">Archive</a>
    <a href="#revisions">Revisions</a>
    <a href="#method">Method</a>
  </div>
</nav>

{#if connection.waiting > 0}
  <p class="status" role="status">
    The archive is waking up. Its free server sleeps when nobody is using it and takes about a
    minute to start.
  </p>
{:else if connection.failed}
  <p class="status failed" role="alert">{connection.failed}</p>
{/if}

<main id="top">
  <Hero series={active} />
  <TwoClocks firstCapture={health?.first_capture} />
  <Spotlight series={active} />
  <TimeMachine series={active} />
  <RevisionBoard series={active} />
  <ThisWeek {catalogue} />
  <Method />
</main>

<footer>
  <p>
    Vintage is an open archive. Data: CSO (CC BY 4.0), ECB statistics, Eurostat, and OECD Main
    Economic Indicators revisions database. Built by
    <a href="https://github.com/abinashprasana">abinashprasana</a>.
  </p>
</footer>

<style>
  nav {
    position: fixed;
    inset: 0 0 auto;
    z-index: 40;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px var(--gutter);
    background: linear-gradient(var(--ink) 40%, transparent);
  }
  .mark {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-weight: 650;
    font-size: 18px;
    text-decoration: none;
  }
  .links {
    display: flex;
    gap: clamp(14px, 3vw, 32px);
  }
  .links a {
    font-size: 14px;
    color: var(--bone-dim);
    text-decoration: none;
    padding: 12px 0;
  }
  .links a:hover {
    color: var(--bone);
  }
  .status {
    position: fixed;
    z-index: 45;
    left: 50%;
    bottom: 20px;
    transform: translateX(-50%);
    width: min(560px, calc(100% - 32px));
    padding: 14px 18px;
    background: var(--ink-raised);
    border: 1px solid var(--safelight);
    font-size: 14px;
    box-shadow: 0 0 40px var(--safelight-glow);
  }
  .status.failed {
    border-color: var(--bone-dim);
    box-shadow: none;
  }
  footer {
    padding: 40px var(--gutter) 56px;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-size: 14px;
  }
  /* How far down the page the reader is. CSS only, and off for reduced motion. */
  .progress {
    display: none;
  }
  @supports (animation-timeline: scroll()) {
    @media (prefers-reduced-motion: no-preference) {
      :global(html:not(.reduce-motion)) .progress {
        display: block;
        position: fixed;
        inset: 0 0 auto;
        height: 2px;
        z-index: 41;
        background: var(--safelight);
        transform-origin: left;
        animation: grow linear both;
        animation-timeline: scroll(root);
      }
    }
  }
  @keyframes grow {
    from {
      transform: scaleX(0);
    }
  }
  @media (max-width: 520px) {
    .links {
      gap: 14px;
    }
    .links a:last-child {
      display: none;
    }
  }
</style>
