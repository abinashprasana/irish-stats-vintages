<script>
  // One slider for the whole site. `text` is what a screen reader says for the current value.
  // `unseen` keeps the label for screen readers only, where the words beside it already say it.
  let { label, value = $bindable(), max, text, oninput, unseen = false } = $props();
</script>

<label>
  <span class:unseen>{label}</span>
  <input
    type="range"
    min="0"
    {max}
    bind:value
    {oninput}
    aria-valuetext={text}
    style:--at={max ? value / max : 1}
  />
</label>

<style>
  label {
    position: relative;
    display: grid;
    font-size: 14px;
    color: var(--lichen);
  }
  .unseen {
    position: absolute;
    clip-path: inset(50%);
    width: 1px;
    height: 1px;
    overflow: hidden;
    white-space: nowrap;
  }
  input {
    --thumb: 22px;
    --track: linear-gradient(var(--asphodel), var(--asphodel)) 0 / calc(var(--thumb) / 2 + var(--at) * (100% - var(--thumb))) 100%
        no-repeat,
      rgb(246 244 236 / 0.2);
    width: 100%;
    height: 40px;
    margin: 0;
    appearance: none;
    background: none;
    cursor: pointer;
  }
  input:focus-visible {
    outline-offset: 0;
    border-radius: 6px;
  }
  input::-webkit-slider-runnable-track {
    height: 6px;
    border-radius: 3px;
    background: var(--track);
  }
  input::-moz-range-track {
    height: 6px;
    border-radius: 3px;
    background: var(--track);
  }
  /* A core seen from the end. */
  input::-webkit-slider-thumb {
    appearance: none;
    width: var(--thumb);
    height: var(--thumb);
    margin-top: -8px;
    border: 5px solid var(--asphodel);
    border-radius: 50%;
    background: var(--deep);
    transition: border-width 140ms;
  }
  input::-moz-range-thumb {
    box-sizing: border-box;
    width: var(--thumb);
    height: var(--thumb);
    border: 5px solid var(--asphodel);
    border-radius: 50%;
    background: var(--deep);
  }
  input:active::-webkit-slider-thumb {
    border-width: 8px;
  }
  @media (pointer: coarse) {
    input {
      --thumb: 26px;
      height: 46px;
    }
    input::-webkit-slider-thumb {
      margin-top: -10px;
    }
  }
</style>
