import { TILE, weave } from "./weave.js";

const fibres = weave(new OffscreenCanvas(TILE, TILE));
postMessage(fibres, [fibres.buffer]);
