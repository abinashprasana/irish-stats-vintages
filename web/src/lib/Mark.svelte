<script>
  // The Vintage mark: a V drawn as one figure printed twice. The left arm is the history both
  // versions share. On the right, the faint arm is the first release and the orange arm is the
  // revision, which swings away from it. With `play`, it animates; changing `run` replays it.
  import { reduced } from "./motion.js";

  let { size = 32, play = true, run = 0 } = $props();
</script>

{#key run}
  <svg
    class:still={reduced || !play}
    width={size}
    height={size}
    viewBox="0 0 32 32"
    fill="none"
    stroke-width="2.5"
    stroke-linecap="square"
    aria-hidden="true"
  >
    <path class="shared" d="M6 6 L16 26" stroke="var(--bone)" />
    <path class="first" d="M16 26 L25 17" stroke="var(--bone)" />
    <path class="revised" d="M16 26 L27 5" stroke="var(--safelight)" />
  </svg>
{/key}

<style>
  svg {
    flex: none;
    overflow: visible;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }
  .first {
    opacity: 0.35;
  }
  .revised {
    transform-box: view-box;
    transform-origin: 16px 26px;
  }
  svg:not(.still) .shared {
    stroke-dasharray: 23;
    animation: draw 0.35s var(--ease) both;
  }
  svg:not(.still) .first {
    stroke-dasharray: 13;
    animation:
      draw 0.3s var(--ease) 0.35s both,
      age 0.45s ease-out 0.65s both;
  }
  svg:not(.still) .revised {
    animation: peel 0.45s var(--ease) 0.65s both;
  }
  @keyframes draw {
    from {
      stroke-dashoffset: 23;
    }
    to {
      stroke-dashoffset: 0;
    }
  }
  @keyframes age {
    from {
      opacity: 1;
    }
    to {
      opacity: 0.35;
    }
  }
  /* The revision starts on top of the first release and swings up to the latest value. */
  @keyframes peel {
    from {
      opacity: 0;
      transform: rotate(17.35deg);
    }
    25% {
      opacity: 1;
    }
    to {
      opacity: 1;
      transform: rotate(0deg);
    }
  }
</style>
