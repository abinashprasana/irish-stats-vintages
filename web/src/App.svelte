<script>
  import { air } from "./lib/air.svelte.js";
  import { read } from "./lib/data.js";
  import Depth from "./lib/Depth.svelte";
  import Mark from "./lib/Mark.svelte";
  import Clay from "./sections/Clay.svelte";
  import Core from "./sections/Core.svelte";
  import Dig from "./sections/Dig.svelte";
  import Moves from "./sections/Moves.svelte";
  import Surface from "./sections/Surface.svelte";
  import Week from "./sections/Week.svelte";

  const PLACES = [
    { id: "top", name: "Surface" },
    { id: "one-figure", name: "One figure" },
    { id: "dig", name: "Dig anywhere" },
    { id: "corrections", name: "Corrections" },
    { id: "this-week", name: "This week" },
    { id: "method", name: "Method" },
  ];

  let digs = $state(0); // plays the mark again

  let archive = $state.raw(null);
  let failed = $state(false);
  async function load() {
    failed = false;
    try {
      archive = await read("archive");
    } catch {
      failed = true;
    }
  }
  load();
  const series = $derived(archive?.series.filter((s) => s.data_status) ?? []);
</script>

<a class="skip" href="#dig">Skip to the figures</a>
<header>
  <a class="mark" href="#top" aria-label="Vintage, back to the top" onpointerenter={() => digs++}>
    <Mark size={34} run={digs} /> Vintage
  </a>
  <button onclick={() => (air.still = !air.still)}>{air.still ? "Start the wind" : "Still the wind"}</button>
</header>
<Depth places={PLACES} />
<main id="top">
  <Surface />
  {#if archive}
    <Core {archive} />
    <Dig {series} />
    <Moves {archive} {series} />
    <Week {archive} />
    <Clay {archive} />
  {:else if failed}
    <section>
      <h2>The rest of the archive didn’t load.</h2>
      <p class="lede">It may just be the connection.</p>
      <button class="button" onclick={load}>Try again</button>
    </section>
  {/if}
</main>

<style>
  .skip {
    position: absolute;
    z-index: 20;
    left: var(--gutter);
    top: -60px;
    padding: 12px 16px;
    background: var(--ink);
    color: var(--cotton);
  }
  .skip:focus {
    top: 8px;
  }
  header {
    position: absolute;
    inset: 0 0 auto;
    z-index: 5;
    display: flex;
    align-items: center;
    gap: 22px;
    padding: 14px var(--gutter);
  }
  .mark {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    min-height: 44px;
    color: var(--ink);
    font: 600 24px/1 var(--display);
    letter-spacing: -0.015em;
    text-decoration: none;
  }
  header button {
    min-height: 40px;
    padding: 0 4px;
    border: 0;
    background: none;
    color: var(--ink);
    font: 500 14px/1 var(--text);
    text-decoration: underline;
    text-underline-offset: 4px;
    cursor: pointer;
  }
</style>
