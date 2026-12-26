import "@fontsource-variable/literata/opsz.css";
import "@fontsource-variable/schibsted-grotesk";
import "./styles/bog.css";
import { mount } from "svelte";
import App from "./App.svelte";
import { veilUrl } from "./lib/peat.js";

mount(App, { target: document.getElementById("app") });

// The page is set on the same peat as the ground. It is drawn once the first screen is up.
(window.requestIdleCallback ?? setTimeout)(async () =>
  document.documentElement.style.setProperty("--fibres", `url(${await veilUrl(0.2)})`),
);
