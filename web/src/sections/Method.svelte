<script>
  import { docsUrl } from "../lib/api.svelte.js";

  const repo = "https://github.com/abinashprasana/irish-stats-vintages";
</script>

<section id="method">
  <div class="head reveal">
    <p class="eyebrow">Method and sources</p>
    <h2>How the archive is kept</h2>
  </div>

  <div class="columns">
    <div class="block reveal">
      <h3>Capture</h3>
      <p>
        Each day a scheduled job asks the CSO which tables changed and fetches those, and fetches
        the ECB series and the OECD's edition history. Every response is stored with its SHA-256
        hash and never overwritten.
      </p>
    </div>
    <div class="block reveal">
      <h3>Two dates per value</h3>
      <p>
        A new row is added whenever a value differs from the last one held. It records the period
        and when the value became known, using the source's timestamp unless the source changed a
        value without moving it.
      </p>
    </div>
    <div class="block reveal">
      <h3>Limits</h3>
      <p>
        Neither the CSO nor the ECB serves past versions. Daily capture began on 29 November
        2026. Before that, CSO history is only what the Internet Archive happened to save, so it
        has gaps and covers five tables. OECD history goes back to 2015 but gives only the month of each edition,
        so its values are dated at the month's end. OECD figures can differ from the CSO's own.
        Growth series are computed by this archive inside each edition, so that rebases do not
        count as revisions.
      </p>
    </div>
    <div class="block reveal">
      <h3>Sources</h3>
      <p>
        Central Statistics Office, Ireland, licensed CC BY 4.0. Source: ECB statistics. The Irish
        harmonised inflation series is compiled by Eurostat (source: Eurostat). OECD (2026), Main
        Economic Indicators: original release data and revisions database. Published values are
        not altered. No source endorses this project.
      </p>
    </div>
  </div>

  <div class="links reveal">
    <a class="button" href={repo}>Code on GitHub</a>
    <a class="button quiet" href={docsUrl}>API documentation</a>
  </div>
</section>

<style>
  .head {
    display: grid;
    gap: 14px;
    margin-bottom: 40px;
  }
  h2 {
    font-size: clamp(36px, 4.6vw, 68px);
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
    gap: 32px 40px;
  }
  .block {
    display: grid;
    gap: 10px;
    align-content: start;
    padding-top: 16px;
    border-top: 1px solid var(--line);
  }
  h3 {
    font-size: 19px;
  }
  .block p {
    color: var(--bone-dim);
    font-size: 15px;
  }
  .links {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 48px;
  }
</style>
