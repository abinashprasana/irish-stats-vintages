<script>
  // With `play`, the ground is flat and then the cut goes down through it. Changing `run` plays it
  // again.
  import { bed, dip, LAYERS } from "./mark.js";
  import { reduced } from "./motion.js";

  let { size = 32, play = true, run = 0 } = $props();
  const id = $props.id();
</script>

{#key run}
  <svg class:play={play && !reduced} width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
    <clipPath id="{id}-round"><circle cx="32" cy="32" r="31" /></clipPath>
    <g clip-path="url(#{id}-round)">
      <rect class="deep" y="30" width="64" height="34" />
      {#each [...LAYERS].reverse() as layer (layer.name)}
        <path class={layer.name} d={bed(layer)} />
      {/each}
      {#each [...LAYERS].reverse() as layer, i (layer.name)}
        <path class="{layer.name} dip" d={dip(layer)} style="--y: {layer.y}px; --i: {i}" />
      {/each}
    </g>
  </svg>
{/key}

<style>
  svg {
    display: block;
    flex: none;
  }
  .sky {
    fill: #92b3c1;
  }
  .gold {
    fill: #f2b51d;
  }
  .tan {
    fill: #b9814f;
  }
  .deep {
    fill: #6b4033;
  }
  .dip {
    transform-box: view-box;
    transform-origin: 32px var(--y);
  }
  /* The oldest layer gives first, so no layer ever shows through the one beneath it. */
  .play .dip {
    animation: dig 900ms cubic-bezier(0.3, 1.45, 0.45, 1) calc(250ms + var(--i) * 90ms) both;
  }
  @keyframes dig {
    from {
      transform: scaleY(0);
    }
  }
</style>
