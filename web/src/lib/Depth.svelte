<script>
  // Where you are in the ground, and the way to everywhere else.
  let { places } = $props();
  let here = $state("top");
  let open = $state(false);
  let sunk = $state(false); // past the grass, with dark ground behind the marks

  function look() {
    const line = innerHeight * 0.45;
    here = places.findLast((p) => document.getElementById(p.id)?.getBoundingClientRect().top <= line)?.id ?? "top";
    sunk = scrollY > innerHeight * 0.3;
  }
  const light = $derived(here === "method" || (here === "top" && !sunk));
</script>

<svelte:window onscroll={look} onresize={look} onkeydown={(e) => e.key === "Escape" && (open = false)} />

<nav aria-label="Sections" class:light class:open class:surface={here === "top"}>
  <button aria-expanded={open} aria-controls="places" onclick={() => (open = !open)}>{open ? "Close" : "Menu"}</button>
  <ul id="places">
    {#each places as p (p.id)}
      <li>
        <a href="#{p.id}" aria-current={here === p.id ? "true" : undefined} onclick={() => (open = false)}>
          <span>{p.name}</span>
        </a>
      </li>
    {/each}
  </ul>
</nav>

<style>
  nav {
    --on: var(--cotton);
    position: fixed;
    z-index: 10;
    right: 22px;
    top: 50%;
    translate: 0 -50%;
    color: var(--on);
  }
  nav.light {
    --on: var(--ink);
  }
  button {
    display: none;
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    border-right: 2px solid color-mix(in srgb, var(--on) 35%, transparent);
  }
  a {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    min-height: 40px;
    padding-right: 16px;
    position: relative;
    color: inherit;
    font: 500 14px/1 var(--text);
    text-decoration: none;
  }
  a::after {
    content: "";
    position: absolute;
    right: -2px;
    width: 10px;
    height: 2px;
    background: var(--on);
    transition: width 250ms var(--settle);
  }
  a[aria-current]::after {
    width: 18px;
    height: 4px;
  }
  span {
    padding: 6px 9px;
    border-radius: 4px;
    opacity: 0;
    transition: opacity 180ms;
  }
  nav:hover span,
  nav:focus-within span,
  nav:not(.surface) a[aria-current] span {
    opacity: 1;
  }
  a[aria-current] span {
    margin-right: 8px;
  }
  nav:hover span,
  nav:focus-within span {
    background: var(--ink);
    color: var(--cotton);
  }
  @media (max-width: 1099px) {
    nav {
      top: 14px;
      right: var(--gutter);
      translate: none;
    }
    button {
      display: block;
      margin-left: auto;
      min-height: 44px;
      padding: 0 16px;
      border: 0;
      border-radius: 4px;
      background: var(--ink);
      color: var(--cotton);
      font: 600 15px/1 var(--text);
      cursor: pointer;
    }
    ul {
      display: none;
      margin-top: 6px;
      padding: 8px;
      border: 0;
      border-radius: 6px;
      background: var(--ink);
      color: var(--cotton);
    }
    .open ul {
      display: block;
    }
    a {
      justify-content: flex-start;
      min-height: 46px;
    }
    a::after {
      display: none;
    }
    span {
      opacity: 1;
    }
    a[aria-current] {
      color: var(--asphodel);
    }
  }
</style>
