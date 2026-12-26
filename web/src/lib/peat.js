// The page's one material, shared by the 3D ground, the flat ground, the core and the background.
// It is drawn away from the page's own thread, so nothing waits for it.
import { TILE, weave } from "./weave.js";

let made;
export const peat = new Promise((done) => {
  const here = () => done(weave(document.createElement("canvas")));
  if (typeof document === "undefined") return; // tests
  if (typeof OffscreenCanvas === "undefined") return here();
  const worker = new Worker(new URL("./peat.worker.js", import.meta.url), { type: "module" });
  worker.onmessage = ({ data }) => {
    done(data);
    worker.terminate();
  };
  worker.onerror = here;
}).then((fibres) => (made = fibres));

// The same fibres as light and shade on nothing, to lay over a colour.
// Nothing until they are drawn.
const veils = new Map();
export function veil(strength) {
  if (!made) return null;
  if (veils.has(strength)) return veils.get(strength);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = TILE;
  const g = canvas.getContext("2d");
  const pixels = g.createImageData(TILE, TILE);
  const whole = new Uint32Array(pixels.data.buffer); // opacity, blue, green, red
  made.forEach((v, i) => {
    const light = v > 128;
    const alpha = Math.min(Math.abs(v - 128) * strength * (light ? 0.7 : 1), 255);
    whole[i] = (alpha << 24) | (light ? 0xc4e2ff : 0);
  });
  g.putImageData(pixels, 0, 0);
  veils.set(strength, canvas);
  return canvas;
}
export async function veilUrl(strength) {
  await peat;
  return new Promise((done) => veil(strength).toBlob((blob) => done(URL.createObjectURL(blob))));
}
