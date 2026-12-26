<script>
  // The bottom of the page: how the archive works, what it can't tell you, and where it's from.
  import { onMount } from "svelte";
  import { dayLabel } from "../lib/format.js";
  import Mark from "../lib/Mark.svelte";
  import { reduced } from "../lib/motion.js";

  let { archive } = $props();
  const REPO = "https://github.com/abinashprasana/irish-stats-vintages";
  const API = `${import.meta.env.VITE_API_URL ?? "https://vintage-api-fv9r.onrender.com"}/docs`;

  let canvas;
  let relic;
  let ready = $state(false);
  let sign;
  let seen = $state(0); // the mark digs again each time the end of the page comes into view
  let dragged = 0;
  let held = null;

  onMount(() => {
    // The model is fetched only when someone gets near the bottom.
    const near = new IntersectionObserver(
      async ([entry]) => {
        if (!entry.isIntersecting) return;
        near.disconnect();
        try {
          const { createRelic } = await import("../lib/relic.js");
          relic = createRelic(canvas, `${import.meta.env.BASE_URL}models/oak.glb`, () => (ready = true));
          pass();
        } catch (error) {
          console.warn("The bog oak is not shown.", error);
        }
      },
      { rootMargin: "700px" },
    );
    near.observe(canvas);
    const end = new IntersectionObserver(([entry]) => entry.isIntersecting && seen++);
    end.observe(sign);
    return () => {
      near.disconnect();
      end.disconnect();
      relic?.destroy();
    };
  });
  function pass() {
    if (!relic) return;
    const seen = reduced ? 0 : (innerHeight - canvas.getBoundingClientRect().top) / innerHeight;
    relic.turn(-0.5 + seen * 0.8 + dragged);
  }
  function move(event) {
    if (held === null) return;
    dragged += (event.clientX - held) * 0.009;
    held = event.clientX;
    pass();
  }
</script>

<svelte:window onscroll={pass} />

<section id="method">
  <div class="top">
    <div>
      <h2>Down at the clay</h2>
      <p class="lede">
        A bog keeps what falls into it. This oak could have lain in one for thousands of years.
        Vintage tries to do the same for numbers.
      </p>
    </div>
    <canvas
      class:ready
      bind:this={canvas}
      onpointerdown={(e) => {
        held = e.clientX;
        e.currentTarget.setPointerCapture(e.pointerId);
      }}
      onpointermove={move}
      onpointerup={() => (held = null)}
      onpointercancel={() => (held = null)}
    >A black, gnarled stump of bog oak.</canvas>
  </div>

  <div class="columns">
    <div>
      <h3>How it works</h3>
      <p>
        Once a day it asks the CSO, the ECB and the OECD for their latest figures and keeps each
        answer as it arrived. When a number differs from the one before, the new one goes on top.
        Nothing underneath is touched.
      </p>
      <p>
        Every value has two dates: the period it describes, and the day it became known. That’s what
        lets you stand on any date and look around.
      </p>
      <p>
        {archive.summary.observations.toLocaleString("en-IE")} values are held. The last check was on
        {dayLabel(archive.summary.latest_check)}.
      </p>
    </div>
    <div>
      <h3>What this can’t tell you</h3>
      <p>
        Daily checks began on {dayLabel(archive.summary.first_capture)}. Before that, the CSO’s history
        is whatever the Internet Archive happened to save, so there are gaps, and five of its tables
        are covered.
      </p>
      <p>
        The OECD’s editions go back to 2015 but give only a month, so each is dated to that month’s
        end. Its figures for Ireland can differ from the CSO’s own.
      </p>
      <p>
        A figure that changes and changes back between two checks is never seen. The two OECD growth
        series are worked out here, from the levels in each edition.
      </p>
    </div>
    <div>
      <h3>Where it comes from</h3>
      <p>
        <a href="https://data.cso.ie">Central Statistics Office</a>, under CC BY 4.0.
        <a href="https://data.ecb.europa.eu">European Central Bank</a>, with Irish inflation compiled
        by Eurostat. <a href="https://data-explorer.oecd.org">OECD</a> (2026), Main Economic Indicators:
        original release data and revisions database.
        <a href="https://web.archive.org">Internet Archive</a>.
      </p>
      <p>None of them endorses this project. The scenery is an illustration, made with AI tools.</p>
      <p class="links">
        <a class="button" href={API}>Use the API</a>
        <a class="button quiet" href={REPO}>See the code</a>
      </p>
    </div>
  </div>
  <footer>
    <p class="sign" bind:this={sign}><Mark size={56} run={seen} /> Vintage</p>
    <p>Made by <a href="https://github.com/abinashprasana">Abinash Prasana Selvanathan</a></p>
    <a href="#top">Back up to the surface</a>
  </footer>
</section>

<style>
  section {
    position: relative;
    --lichen: #45504d;
    padding-bottom: 32px;
    color: var(--ink);
    isolation: isolate;
  }
  /* Peat ends in a ragged line. Under it is the pale clay of the lake that was there first. */
  section::before {
    --edge: clamp(26px, 4.4vw, 64px);
    content: "";
    position: absolute;
    inset: 0;
    z-index: -1;
    background: linear-gradient(#cfd2cb, #b9bfba);
    mask:
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 60' preserveAspectRatio='none'%3E%3Cpath d='M0 60H1200V22C1150 34 1118 20 1060 30S960 52 900 40 800 16 730 26 640 50 570 44 470 20 400 30 300 54 230 42 110 18 60 28 14 34 0 30Z'/%3E%3C/svg%3E")
        0 0 / 100% var(--edge) no-repeat,
      linear-gradient(#000, #000) 0 calc(var(--edge) - 1px) / 100% 100% no-repeat;
  }
  .top {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr);
    align-items: center;
    gap: 32px;
  }
  canvas {
    width: 100%;
    height: clamp(300px, 38vw, 540px);
    opacity: 0;
    background: radial-gradient(40% 10% at 50% 87%, rgb(22 33 31 / 0.4), transparent);
    cursor: grab;
    touch-action: pan-y;
    transition: opacity 900ms var(--settle);
  }
  canvas.ready {
    opacity: 1;
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
    gap: 40px clamp(32px, 5vw, 80px);
    margin-top: 40px;
  }
  .columns p + p {
    margin-top: 12px;
  }
  h3 {
    margin-bottom: 12px;
    font: 560 25px/1.15 var(--display);
  }
  a {
    color: inherit;
  }
  .columns .links {
    margin-top: 24px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .button {
    background: var(--ink);
    color: var(--cotton);
  }
  .button.quiet {
    background: none;
    color: var(--ink);
    box-shadow: inset 0 0 0 1.5px var(--ink);
  }
  .sign {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-basis: 100%;
    margin-bottom: 8px;
    font: 600 40px/1 var(--display);
    letter-spacing: -0.02em;
  }
  footer {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px 32px;
    margin-top: 88px;
    padding-top: 20px;
    border-top: 1px solid rgb(22 33 31 / 0.3);
    font-size: 15px;
  }
  @media (max-width: 899px) {
    .top {
      grid-template-columns: minmax(0, 1fr);
    }
  }
</style>
