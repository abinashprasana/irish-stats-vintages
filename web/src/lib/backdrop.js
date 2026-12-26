// The painting, brought to life. Clouds drift, mist crosses the far bog, a gust darkens the pools
// and runs through the plants. Plain WebGL, so it is ready long before the 3D ground.
import { ACROSS, GRAIN, grain, GUST, NOISE } from "./wind.js";

const HORIZON = 0.57; // how far down the painting the bog begins

const vertex = `attribute vec2 p; varying vec2 uv;
  void main() { uv = vec2(p.x * 0.5 + 0.5, 0.5 - p.y * 0.5); gl_Position = vec4(p, 0.0, 1.0); }`;

const fragment = `precision highp float;
  varying vec2 uv;
  uniform sampler2D uArt, uMap;
  uniform float uTime;
  uniform vec2 uCover;  // part of the painting the box shows, across and down
  uniform vec3 uCrop;   // where a cropped painting sits in the full one: start, width, 1 / aspect
  ${NOISE}
  ${GUST}
  float drift(vec2 p) {
    return 0.55 * noise(p) + 0.3 * noise(p * 2.3 + 7.0) + 0.15 * noise(p * 5.1 + 3.0);
  }
  void main() {
    vec2 at = vec2(0.5 + (uv.x - 0.5) * uCover.x, 1.0 - (1.0 - uv.y) * uCover.y);
    vec3 what = texture2D(uMap, vec2(uCrop.x + at.x * uCrop.y, at.y)).rgb;

    // Seen from standing height, the ground runs away fast towards the horizon.
    float down = max(at.y - ${HORIZON}, 0.012);
    float far = 0.43 / down;
    vec2 metres = vec2((uv.x - 0.5) * ${ACROSS.toFixed(1)} * far, far * 5.0);
    float g = gust(metres, uTime);
    float before = gust(metres, uTime - 0.45);

    // Plants lean with the gust and swing as it changes. Each patch has its own timing.
    float patch_ = noise(vec2(at.x * 90.0, at.y * 60.0));
    float swing = sin(uTime * 6.6 + patch_ * 12.0 + metres.x) * (0.25 + g);
    float lean = g * 1.1 + (g - before) * 1.6 + swing * 0.35;
    at.x -= what.g * lean * (0.4 + 0.9 * patch_) * 0.0024 * uCrop.y / max(uCrop.y * uCrop.y, 0.2);

    // Ripples are far wider than they are tall from here. They live only while the gust does.
    vec2 ripple = vec2(metres.x * 1.6, 1.0 / down * 5.0);
    float wave = sin(ripple.y * 9.0 - uTime * 3.2 + noise(ripple * vec2(1.4, 3.0)) * 6.0);
    at.y += what.r * wave * (0.0006 + 0.0032 * g) * smoothstep(0.03, 0.2, down);
    at.x += what.r * wave * 0.0012 * g;

    vec3 c = texture2D(uArt, at).rgb;

    // Only the clouds move, not the glow behind them: slide the detail over a still, blurred sky.
    if (what.b > 0.0) {
      float slide = uTime * 0.0011;
      vec2 from = vec2(abs(mod(at.x - slide + 1.0, 2.0) - 1.0), at.y);
      vec3 cloud = texture2D(uArt, from).rgb - texture2D(uArt, from, 6.0).rgb;
      c = mix(c, texture2D(uArt, at, 6.0).rgb + cloud, what.b);
    }

    // Ruffled water stops mirroring the bright sky, so the gust shows as a dark patch.
    c *= 1.0 - what.r * g * 0.3;
    c += what.r * g * 0.22 * smoothstep(0.86, 1.0, noise(vec2(ripple.x * 9.0, ripple.y * 14.0 - uTime * 2.0)));
    // Leaves turn their paler side up as the wave passes.
    c *= 1.0 + what.g * (g * 0.1 + (g - before) * 0.16);

    // Mist lies on the far bog and thins from its edges.
    float lie = smoothstep(0.53, 0.575, at.y) * smoothstep(0.69, 0.6, at.y);
    float mist = drift(vec2(at.x * uCrop.y * 7.0 - uTime * 0.035, at.y * 26.0 + uTime * 0.008));
    c = mix(c, vec3(0.90, 0.915, 0.90), lie * smoothstep(0.42, 0.85, mist) * 0.62);

    gl_FragColor = vec4(c, 1.0);
  }`;

function compile(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
  return shader;
}

const loaded = (src) =>
  new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = reject;
    image.src = src;
  });

// image: the painting already on the page. Whichever crop the browser chose is the one animated.
export async function createBackdrop(canvas, image, mapSrc, onready) {
  await image.decode();
  const map = await loaded(mapSrc);
  const gl = canvas.getContext("webgl", { antialias: false, powerPreference: "low-power" });
  if (!gl) return null;
  const program = gl.createProgram();
  gl.attachShader(program, compile(gl, gl.VERTEX_SHADER, vertex));
  gl.attachShader(program, compile(gl, gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(gl.getAttribLocation(program, "p"));
  gl.vertexAttribPointer(gl.getAttribLocation(program, "p"), 2, gl.FLOAT, false, 0, 0);
  const uniform = (name) => gl.getUniformLocation(program, name);

  // Blurred copies are needed for the sky, and WebGL 1 makes them only at powers of two.
  const square = document.createElement("canvas");
  const side = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), 2048);
  square.width = side;
  square.height = side / 2;
  square.getContext("2d").drawImage(image, 0, 0, square.width, square.height);
  [square, map].forEach((source, unit) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, source);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (unit === 0) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, unit ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR);
  });
  gl.activeTexture(gl.TEXTURE2);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, GRAIN, GRAIN, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, grain);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.uniform1i(uniform("uGrain"), 2);
  gl.uniform1i(uniform("uArt"), 0);
  gl.uniform1i(uniform("uMap"), 1);
  const time = uniform("uTime");

  function resize() {
    const [w, h] = [canvas.clientWidth, canvas.clientHeight];
    const ratio = Math.min(devicePixelRatio, 1.25);
    canvas.width = w * ratio;
    canvas.height = h * ratio;
    gl.viewport(0, 0, canvas.width, canvas.height);
    const [iw, ih] = [image.naturalWidth, image.naturalHeight];
    const scale = Math.max(w / iw, h / ih); // object-fit: cover, held to the bottom
    gl.uniform2f(uniform("uCover"), w / (iw * scale), h / (ih * scale));
    const tall = ih > iw;
    gl.uniform3f(uniform("uCrop"), tall ? 300 / 3012 : 0, tall ? 1050 / 3012 : 1, ih / iw);
  }
  const sizes = new ResizeObserver(resize);
  sizes.observe(canvas);
  resize();
  let first = true;
  return {
    draw(t) {
      gl.uniform1f(time, t);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (first) onready();
      first = false;
    },
    destroy: () => sizes.disconnect(),
  };
}

// A few waders now and then. They lift off the far bog and pass out of sight on the open side of
// the sky, so they grow as they come and never cross the words.
export function createBirds(canvas) {
  const g = canvas.getContext("2d");
  let flock = null;
  let next = null;
  return {
    draw(t) {
      next ??= t + 6;
      const [w, h] = [canvas.clientWidth, canvas.clientHeight];
      if (!flock) {
        if (t < next) return;
        flock = {
          born: t,
          from: 0.5 + Math.random() * 0.12,
          rise: w < 700 ? 0.05 : 0.2 + Math.random() * 0.12,
          birds: Array.from({ length: 3 + Math.floor(Math.random() * 3) }, (_, i) => ({
            late: i * (0.45 + Math.random() * 0.25),
            side: (i % 2 ? 1 : -1) * i * (4 + Math.random() * 3),
            beat: 4.1 + Math.random() * 0.5, // wingbeats a second
            phase: Math.random() * 6.28,
            size: 8 + Math.random() * 1.6,
          })),
        };
      }
      const ratio = Math.min(devicePixelRatio, 2);
      if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
        canvas.width = Math.round(w * ratio);
        canvas.height = Math.round(h * ratio);
      }
      g.setTransform(ratio, 0, 0, ratio, 0, 0);
      g.clearRect(0, 0, w, h);
      g.lineCap = g.lineJoin = "round";
      let left = 0;
      for (const b of flock.birds) {
        const run = (t - flock.born - b.late) / 17;
        if (run < 1) left++;
        if (run < 0 || run >= 1) continue;
        const near = 0.28 + 0.72 * run * run; // closer means larger, and faster across the sky
        const x = w * (flock.from + (1.06 - flock.from) * run ** 1.5);
        const beat = t * b.beat * 6.283 + b.phase;
        // Flaps, then glides for a moment. The body lifts as the wings push down.
        const effort = Math.min(1, Math.max(0, 0.6 + 1.6 * Math.sin(t * 0.8 + b.phase)));
        const arm = Math.sin(beat) * (0.2 + 0.8 * effort);
        const tip = Math.sin(beat - 0.9) * (0.2 + 0.8 * effort); // the wingtip follows the arm
        const s = b.size * near;
        const y = h * (0.5 - flock.rise * run ** 1.3) + b.side * near - Math.cos(beat) * 0.09 * s * effort;
        g.strokeStyle = `rgba(38, 50, 54, ${Math.min(run * 9, 1) * (0.45 + 0.4 * run)})`;
        g.lineWidth = Math.max(0.17 * s, 0.7);
        g.beginPath();
        g.moveTo(x - s * 0.55, y);
        g.lineTo(x + s * 0.8, y + 0.05 * s);
        g.stroke();
        g.lineWidth = Math.max(0.13 * s, 0.6);
        g.beginPath();
        for (const [spread, depth] of [[-0.3, 1], [0.25, 0.8]]) {
          g.moveTo(x, y);
          g.lineTo(x + spread * s * 0.7, y - arm * s * 0.75 * depth - 0.1 * s);
          g.lineTo(x + spread * s * 1.5 - s * 0.35, y - (arm * 0.75 + tip * 0.85) * s * depth);
        }
        g.stroke();
      }
      if (!left) {
        flock = null;
        next = t + 24 + Math.random() * 30;
      }
    },
  };
}
