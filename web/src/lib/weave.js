// Peat, drawn fibre by fibre: matted stems lying along the layers, crumbs of moss and a few roots.
export const TILE = 1024;

// Brightness from 0 to 255 around a middle of 128. The edges meet, so it can repeat.
export function weave(canvas) {
  canvas.width = canvas.height = TILE;
  // Kept off the graphics card, where thousands of small strokes are slower and must be read back.
  const g = canvas.getContext("2d", { willReadFrequently: true });
  g.fillStyle = "rgb(128 128 128)";
  g.fillRect(0, 0, TILE, TILE);
  g.lineCap = "round";
  let s = 20150430; // the first edition held
  const next = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;

  function fibre(length, slope, wide, tone, strength) {
    const [x, y] = [next() * TILE, next() * TILE];
    const angle = (next() - 0.5) * slope;
    const [dx, dy] = [Math.cos(angle) * length, Math.sin(angle) * length];
    const sag = (next() - 0.5) * length * 0.22;
    // Anything that crosses an edge is drawn again on the other side.
    for (const ox of x + dx > TILE ? [0, -TILE] : [0]) {
      const reach = Math.abs(dy) + Math.abs(sag) + wide + 2;
      for (const oy of y < reach ? [0, TILE] : y > TILE - reach ? [0, -TILE] : [0]) {
        // Each fibre shades the one under it, which is what makes the mat look deep.
        for (const [drop, colour, alpha] of [[wide * 0.8, 0, strength * 0.7], [0, tone, strength]]) {
          g.strokeStyle = `rgb(${colour} ${colour} ${colour} / ${alpha})`;
          g.lineWidth = wide;
          g.beginPath();
          g.moveTo(x + ox, y + oy + drop);
          g.quadraticCurveTo(x + ox + dx / 2, y + oy + dy / 2 + sag + drop, x + ox + dx, y + oy + dy + drop);
          g.stroke();
        }
      }
    }
  }
  for (let i = 0; i < 260; i++) fibre(160 + next() * 320, 0.12, 8 + next() * 22, next() < 0.5 ? 60 : 190, 0.1);
  for (let i = 0; i < 5200; i++) fibre(14 + next() * 70, 0.7, 0.8 + next() * 1.6, 70 + next() * 150, 0.4);
  for (let i = 0; i < 6500; i++) fibre(2 + next() * 8, 6, 1 + next() * 2.4, 50 + next() * 180, 0.42);
  for (let i = 0; i < 1300; i++) fibre(30 + next() * 110, 0.32, 0.7 + next() * 1.2, 130 + next() * 115, 0.45);
  for (let i = 0; i < 50; i++) fibre(20 + next() * 46, 1.9, 1.2 + next() * 1.4, 225, 0.45);

  const { data } = g.getImageData(0, 0, TILE, TILE);
  const out = new Uint8Array(TILE * TILE);
  let sum = 0, square = 0;
  for (let i = 0; i < out.length; i++) {
    sum += data[i * 4];
    square += data[i * 4] ** 2;
  }
  const mean = sum / out.length;
  const scale = 40 / Math.sqrt(square / out.length - mean ** 2);
  for (let i = 0; i < out.length; i++) out[i] = Math.min(Math.max(128 + (data[i * 4] - mean) * scale, 0), 255);
  return out;
}
