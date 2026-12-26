// The ground in 3D. Layers later than the chosen date step back, as in a dig, and leave a ledge at
// what was known then. The corer stands on that ledge.
import {
  BufferAttribute,
  BufferGeometry,
  DataTexture,
  DirectionalLight,
  DoubleSide,
  Group,
  HemisphereLight,
  InstancedBufferAttribute,
  InstancedMesh,
  LinearFilter,
  LinearMipmapLinearFilter,
  Matrix4,
  Mesh,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  Quaternion,
  RedFormat,
  RepeatWrapping,
  Scene,
  ShaderMaterial,
  SRGBColorSpace,
  TextureLoader,
  Vector2,
  Vector3,
  WebGLRenderer,
  Box3,
} from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { dress } from "./dress.js";
import { columnX, RAMP, refine, surface, tint, TOP, VIEW } from "./ground.js";
import { TILE } from "./weave.js";
import { ACROSS, gust, sway } from "./wind.js";

const LEDGE = 1.7; // how far the later layers step back
const FLOOR = -16;
const FOV = 24;
const PITCH = 0.2;
const BITE = 0.62; // how far the corer goes into the peat below the date it is reading
const CLEAREST = 5.5e6; // most points to draw, however fine the screen

const vec = (c) => `vec3(${c.map((v) => (v / 255).toFixed(4)).join(", ")})`;
const common = /* glsl */ `
  uniform float uCut, uCount, uStep, uKnown;
  uniform vec2 uTool; // across, and the height of its tip
  uniform sampler2D uPeat;
  vec3 ramp(float age) {
    vec3 c = ${vec(RAMP[0][1])};
    ${RAMP.slice(1).map(([at, c], i) => `c = mix(c, ${vec(c)}, clamp((age - ${RAMP[i][0].toFixed(3)}) / ${(at - RAMP[i][0]).toFixed(3)}, 0.0, 1.0));`).join("\n    ")}
    return c;
  }
  // Fibres at their own size, over slow changes in tone that hide where the picture repeats.
  float fibres(vec2 p) {
    return texture2D(uPeat, p / 6.0).r * 0.8 + texture2D(uPeat, p / vec2(31.0, 17.0) + 0.37, 3.0).r * 0.2;
  }
  // The hole the corer has made, seen where the cut passes through it.
  float bore(vec2 p) {
    float across = abs(p.x - uTool.x);
    float in_ = smoothstep(0.34, 0.15, across) * smoothstep(uTool.y - 0.14, uTool.y + 0.06, p.y);
    return 1.0 - 0.72 * in_;
  }
  const vec3 UNDUG = vec3(0.118, 0.082, 0.09);`;

const material = (uniforms, vertexShader, fragmentShader, extra = {}) =>
  new ShaderMaterial({
    uniforms,
    vertexShader,
    fragmentShader: `${common}\n${fragmentShader}\n`,
    side: DoubleSide,
    ...extra,
  });

// A strip across every column with two edges, rewritten as the ledge moves.
function strip(columns, mat) {
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new BufferAttribute(new Float32Array(columns * 6), 3));
  const edge = new Float32Array(columns * 2);
  const index = [];
  for (let i = 0; i < columns; i++) {
    edge[i * 2 + 1] = 1;
    if (i) index.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1);
  }
  geometry.setAttribute("aEdge", new BufferAttribute(edge, 1));
  geometry.setIndex(index);
  const mesh = new Mesh(geometry, mat);
  mesh.frustumCulled = false;
  return mesh;
}

// How each plant answers the wind. swing: how often it rocks when let go, a second. drag: how
// quickly that dies away. give: how far a full gust lays it over. Taller and softer is slower.
const PLANTS = [
  { file: "cotton", wide: 0.85, tall: [1.0, 1.75], many: 10, swing: 1.05, drag: 0.1, give: 0.34, loose: 0.05 },
  { file: "sedge", wide: 1.0, tall: [0.8, 1.6], many: 26, swing: 1.5, drag: 0.14, give: 0.28, loose: 0.07 },
  { file: "heather", wide: 1.2, tall: [0.7, 1.15], many: 13, swing: 2.4, drag: 0.22, give: 0.09, loose: 0.02 },
];

const gather = (x) => x + 0.045 * Math.sin(x * 34 + 1.2) + 0.02 * Math.sin(x * 71);

// The same scatter every time, so the page does not look different on each visit.
function scatter(seed) {
  let s = seed;
  return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
}

export function createScene(canvas, ground, { base, still, fibres, onframe }) {
  let calm = still;
  const n = ground.periods.length;
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.outputColorSpace = SRGBColorSpace;
  const scene = new Scene();
  const camera = new PerspectiveCamera(FOV, 1, 1, 80);
  const distance = VIEW / 2 / Math.tan((FOV * Math.PI) / 360);
  const centre = -(0.5 - TOP) * VIEW;

  // One column beyond the data at each side, so the ground runs off both edges of the screen.
  const fine = refine(ground);
  const columns = fine.columns + 2;
  const at = (c) => Math.min(Math.max(c - 1, 0), fine.columns - 1);
  const unit = (c) => (c === 0 ? -0.66 : c === columns - 1 ? 0.66 : columnX(c - 1, fine.columns));
  const MARGIN = Math.round(0.03 * fine.columns); // the column the labels at the side stand over
  // Height of the ground at a depth between two layers, at one drawn column.
  function level(cut, c) {
    const k = Math.min(Math.floor(cut), ground.count - 1);
    const [low, high] = [fine.heights[k][c], fine.heights[Math.min(k + 1, ground.count - 1)][c]];
    return low + (high - low) * (cut - k);
  }

  const mat = new DataTexture(fibres, TILE, TILE, RedFormat);
  mat.wrapS = mat.wrapT = RepeatWrapping;
  mat.magFilter = LinearFilter;
  mat.minFilter = LinearMipmapLinearFilter;
  mat.generateMipmaps = true;
  mat.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 4); // the ledge is seen edge on
  mat.needsUpdate = true;
  const uniforms = {
    uPeat: { value: mat },
    uCut: { value: ground.count - 1 },
    uCount: { value: ground.count },
    uStep: { value: ground.step },
    uKnown: { value: 99 }, // how far across anything was known
    uTool: { value: new Vector2(99, 0) },
  };

  // Every layer's cut face in one mesh. The shader moves the later ones back.
  const position = [], layer = [], edge = [], index = [];
  for (let k = 0; k < ground.count; k++) {
    // One period past the last known one. The undug ground is drawn over it, with a clean edge.
    const end = ground.ends[k] >= n - 1 ? columns - 1 : (ground.ends[k] + 1) * fine.parts + 1;
    const from = position.length / 3;
    for (let c = 0; c <= end; c++) {
      const top = fine.heights[k][at(c)];
      const below = k ? fine.heights[k - 1][at(c)] : top - ground.step * 2;
      position.push(unit(c), below, 0, unit(c), top, 0);
      layer.push(k, tint(k), +ground.newYear[k], k, tint(k), +ground.newYear[k]);
      edge.push(0, 1);
      const v = from + c * 2;
      if (c) index.push(v - 2, v, v - 1, v - 1, v, v + 1);
    }
  }
  const faces = new BufferGeometry();
  faces.setAttribute("position", new BufferAttribute(new Float32Array(position), 3));
  faces.setAttribute("aLayer", new BufferAttribute(new Float32Array(layer), 3));
  faces.setAttribute("aEdge", new BufferAttribute(new Float32Array(edge), 1));
  faces.setIndex(index);
  const wall = new Mesh(
    faces,
    material(
      uniforms,
      `attribute vec3 aLayer; attribute float aEdge; uniform float uCut;
       varying vec3 vLayer, vAt; varying float vEdge, vBack;
       void main() {
         vLayer = aLayer; vEdge = aEdge;
         vBack = smoothstep(0.0, 1.0, aLayer.x - uCut);
         vec4 at = modelMatrix * vec4(position.xy, -vBack * ${LEDGE.toFixed(2)}, 1.0);
         vAt = at.xyz;
         gl_Position = projectionMatrix * viewMatrix * at;
       }`,
      `varying vec3 vLayer, vAt; varying float vEdge, vBack;
       void main() {
         vec3 c = ramp(1.0 - vLayer.x / max(uCount - 1.0, 1.0)) * vLayer.y;
         // The fibres lie along the layers, so they rise and fall with them.
         float n = fibres(vec2(vAt.x, (vLayer.x + vEdge) * uStep));
         c *= 0.42 + 1.16 * n;
         float w = fwidth(vEdge);
         c += vec3(1.0, 0.9, 0.76) * vLayer.z * 0.26 * (0.6 + 0.8 * n) * smoothstep(1.0 - 1.5 * w, 1.0, vEdge);
         // The wall behind the ledge is the same peat in shade, deepest in the corner.
         float above = (vLayer.x + vEdge - uCut) * uStep;
         float shade = 0.72 - 0.34 * exp(-above * 2.6);
         // The corer's shadow falls across it, away from the sun.
         shade *= 1.0 - 0.3 * smoothstep(0.16, 0.03, abs(vAt.x - uTool.x - 0.62)) * smoothstep(3.0, 2.2, above);
         c *= mix(bore(vAt.xy), shade, vBack);
         gl_FragColor = vec4(c, 1.0);
       }`,
    ),
  );
  wall.frustumCulled = false;

  const plain = `varying vec3 vAt; varying float vEdge; attribute float aEdge;
    void main() { vEdge = aEdge; vec4 at = modelMatrix * vec4(position, 1.0); vAt = at.xyz;
      gl_Position = projectionMatrix * viewMatrix * at; }`;
  const front = strip(
    columns,
    material(
      uniforms,
      plain,
      `varying vec3 vAt; void main() {
         gl_FragColor = vec4(UNDUG * (0.5 + 1.0 * fibres(vAt.xy)) * bore(vAt.xy), 1.0); }`,
    ),
  );
  const floor = strip(
    columns,
    material(
      uniforms,
      plain,
      `varying vec3 vAt; varying float vEdge; void main() {
         float age = 1.0 - uCut / max(uCount - 1.0, 1.0);
         vec2 p = vec2(vAt.x, vAt.z * 1.4);
         float n = fibres(p + 3.0);
         // Trodden peat catches the sky, so it is a little lighter than the cut below it.
         vec3 c = ramp(age) * (0.5 + 1.3 * n);
         c = mix(c, UNDUG * (0.7 + 1.1 * n), smoothstep(uKnown - 0.04, uKnown + 0.04, vAt.x));
         c *= 1.0 - 0.5 * smoothstep(0.45, 1.0, vEdge) * smoothstep(0.0, 0.03, age);
         vec2 off = (vAt.xz - vec2(uTool.x, 0.0)) * vec2(1.0, 0.9);
         c *= 0.35 + 0.65 * smoothstep(0.12, 0.55, length(off - vec2(0.08, 0.0)));
         gl_FragColor = vec4(c, 1.0); }`,
    ),
  );
  const top = strip(
    columns,
    material(
      uniforms,
      plain,
      `varying vec3 vAt; varying float vEdge; void main() {
         vec2 p = vec2(vAt.x, vAt.z * 1.7);
         float n = fibres(p * 1.6);
         float patch_ = texture2D(uPeat, p / 41.0).r;
         vec3 c = mix(vec3(0.36, 0.43, 0.17), vec3(0.50, 0.33, 0.18), smoothstep(0.52, 0.66, patch_));
         gl_FragColor = vec4(c * (0.35 + 1.2 * n), 1.0 - smoothstep(0.1, 0.75, vEdge)); }`,
      { transparent: true, depthWrite: false },
    ),
  );
  // Drawn last and over the corer, so the line reads straight through.
  const gold = (alpha) =>
    material(
      uniforms,
      plain,
      `varying float vEdge; varying vec3 vAt; void main() {
         float across = 1.0 - abs(vEdge * 2.0 - 1.0);
         gl_FragColor = vec4(0.949, 0.71, 0.114, ${alpha}); }`,
      { transparent: true, depthWrite: false, depthTest: false },
    );
  const glow = strip(columns, gold("0.26 * across * across * smoothstep(uKnown, uKnown - 0.4, vAt.x)"));
  const line = strip(columns, gold("clamp(across / fwidth(vEdge) * 0.5, 0.0, 1.0)"));
  glow.renderOrder = 3;
  line.renderOrder = 4;

  const land = new Group();
  land.add(wall, front, floor, top, glow, line);
  scene.add(land);

  scene.add(new HemisphereLight(0xdfe9f0, 0x4a2c24, 1.1));
  const sun = new DirectionalLight(0xfff1d6, 2.4);
  sun.position.set(-8, 9, 10);
  scene.add(sun);
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.7;
  pmrem.dispose();

  const tool = new Group();
  scene.add(tool);
  const toolHeight = 3.7;
  const models = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  models.load(`${base}models/corer.glb`, ({ scene: model }) => {
    const box = new Box3().setFromObject(model);
    const size = box.getSize(new Vector3());
    const scale = toolHeight / size.y;
    const mid = box.getCenter(new Vector3());
    model.scale.setScalar(scale);
    model.position.set(-mid.x * scale, -box.min.y * scale, -mid.z * scale);
    dress(model, { metalness: 0.35, roughness: 0.42 });
    tool.add(model);
    wake();
  });

  const newest = ground.heights.at(-1);
  // Plants stand on the newest layer, behind the dig, so digging never uproots them.
  const small = canvas.clientWidth < 700;
  const beds = PLANTS.map((kind, k) => {
    const next = scatter(97 + k * 31);
    const many = Math.round(kind.many * (small ? 0.5 : 1));
    const plants = Array.from({ length: many }, (_, i) => ({
      // Plants grow in company: pull each towards one of a few places, and leave gaps between.
      across: gather((i + next()) / many - 0.5) * 1.12,
      z: -LEDGE - 0.15 - next() ** 1.5 * 2.6,
      tall: kind.tall[0] + next() * (kind.tall[1] - kind.tall[0]),
      flip: next() < 0.5 ? -1 : 1,
      swing: kind.swing * (0.85 + next() * 0.3),
      drag: kind.drag,
      give: kind.give * (0.8 + next() * 0.4),
      bend: 0,
      speed: 0,
    })).sort((a, b) => a.z - b.z);
    const sheet = new PlaneGeometry(1, 1, 5, 10).translate(0, 0.5, 0);
    const bends = new InstancedBufferAttribute(new Float32Array(many * 2), 2);
    sheet.setAttribute("aBend", bends);
    const uniforms_ = { uArt: { value: null }, uTime: { value: 0 } };
    new TextureLoader().load(`${base}art/${kind.file}.webp`, (texture) => {
      uniforms_.uArt.value = texture;
      mesh.visible = true;
      wake();
    });
    const mesh = new InstancedMesh(
      sheet,
      new ShaderMaterial({
        uniforms: uniforms_,
        transparent: true,
        depthWrite: false,
        side: DoubleSide,
        vertexShader: `attribute vec2 aBend; uniform float uTime; varying vec2 vUv;
          void main() {
            vUv = uv;
            float h = position.y;
            // A stem fixed at the ground curves more the higher you look, and dips as it leans.
            float lean = aBend.x * h * h;
            // Stems in one clump are not tied together, so each trembles in its own time.
            float loose = sin(uTime * 7.0 + uv.x * 11.0 + float(gl_InstanceID) * 2.1) * aBend.y * h * h;
            vec4 at = instanceMatrix * vec4(position, 1.0);
            float tall = length(instanceMatrix[1].xyz);
            at.x += (lean + loose) * tall;
            at.y -= 0.5 * lean * lean * tall;
            gl_Position = projectionMatrix * modelViewMatrix * at;
          }`,
        fragmentShader: `uniform sampler2D uArt; varying vec2 vUv;
          void main() {
            vec4 c = texture2D(uArt, vUv);
            if (c.a < 0.02) discard;
            // The foot of the clump sinks into the moss.
            gl_FragColor = vec4(c.rgb * (0.62 + 0.38 * smoothstep(0.0, 0.3, vUv.y)),
                                c.a * smoothstep(0.0, 0.06, vUv.y));
          }`,
      }),
      many,
    );
    mesh.visible = false;
    mesh.frustumCulled = false;
    mesh.renderOrder = 2;
    scene.add(mesh);
    return { kind, plants, mesh, bends, uniforms: uniforms_ };
  });

  let hummocks = null;
  const mounds = (() => {
    const next = scatter(7);
    const many = small ? 9 : 20;
    return Array.from({ length: many }, (_, i) => ({
      across: ((i + next()) / many - 0.5) * 1.15,
      z: -LEDGE - 0.5 - next() * 2.4,
      size: 0.9 + next() * 1.3,
      turn: next() * 6.28,
      squash: 0.7 + next() * 0.4,
    }));
  })();
  models.load(`${base}models/moss.glb`, ({ scene: model }) => {
    model.updateMatrixWorld(true);
    let found;
    model.traverse((o) => (found ??= o.isMesh ? o : undefined));
    const shape = found.geometry.clone().applyMatrix4(found.matrixWorld);
    shape.computeVertexNormals(); // the model comes without them
    shape.computeBoundingBox();
    const size = shape.boundingBox.getSize(new Vector3());
    const mid = shape.boundingBox.getCenter(new Vector3());
    shape.translate(-mid.x, -shape.boundingBox.min.y, -mid.z).scale(1 / size.x, 1 / size.x, 1 / size.x);
    Object.assign(found.material, { metalness: 0, roughness: 1, envMapIntensity: 0.4 });
    found.material.color.setScalar(0.72);
    hummocks = new InstancedMesh(shape, found.material, mounds.length);
    hummocks.frustumCulled = false;
    scene.add(hummocks);
    plant();
    wake();
  });

  const matrix = new Matrix4();
  const spot = new Vector3();
  const spin = new Quaternion();
  const size3 = new Vector3();
  const up = new Vector3(0, 1, 0);
  // Height of the newest layer at a place across the screen.
  function turf(across) {
    const c = Math.min(Math.max(((across + 0.47) / 0.94) * (n - 1), 0), n - 1);
    const i = Math.floor(c);
    return newest[i] + (newest[Math.min(i + 1, n - 1)] - newest[i]) * (c - i);
  }
  function plant() {
    for (const { kind, plants, mesh } of beds) {
      plants.forEach((p, i) => {
        spot.set(p.across * width, turf(p.across) - 0.06, p.z);
        size3.set(p.tall * kind.wide * p.flip, p.tall, 1);
        mesh.setMatrixAt(i, matrix.compose(spot, spin.identity(), size3));
      });
      mesh.instanceMatrix.needsUpdate = true;
    }
    if (!hummocks) return;
    mounds.forEach((m, i) => {
      spot.set(m.across * width, turf(m.across) - 0.12 * m.size, m.z);
      size3.set(m.size, m.size * m.squash, m.size);
      hummocks.setMatrixAt(i, matrix.compose(spot, spin.setFromAxisAngle(up, m.turn), size3));
    });
    hummocks.instanceMatrix.needsUpdate = true;
  }

  function blow(time, dt) {
    for (const { kind, plants, bends, uniforms: u } of beds) {
      u.uTime.value = time;
      plants.forEach((p, i) => {
        const push = gust(p.across * ACROSS, -p.z, time);
        sway(p, push, dt);
        // A clump lies with the wind whichever way its picture faces.
        bends.setXY(i, p.bend * p.flip, kind.loose * (0.15 + push));
      });
      bends.needsUpdate = true;
    }
  }

  let width = 1;
  const target = { cut: ground.count - 1, column: n - 1, tilt: 0, lift: 0 };
  const now = { ...target };
  const turn = { now: 0, target: 0, rested: ground.count - 1 };
  let held = false;

  function write(mesh, fn) {
    const p = mesh.geometry.attributes.position;
    for (let c = 0; c < columns; c++) {
      const [y0, z0, y1, z1] = fn(at(c));
      p.setXYZ(c * 2, unit(c), y0, z0);
      p.setXYZ(c * 2 + 1, unit(c), y1, z1);
    }
    p.needsUpdate = true;
  }

  // A line of even thickness: its edges lie at right angles to its path, not above and below it.
  // It stops at the last known period. The glow is too wide to follow sharp bends, so it is upright.
  const path = new Float32Array(columns * 2);
  function ribbon(mesh, half, last, upright = false) {
    const p = mesh.geometry.attributes.position;
    for (let c = 0; c < columns; c++) {
      const [a, b] = [Math.max(c - 1, 0), Math.min(c + 1, columns - 1)];
      const [dx, dy] = [path[b * 2] - path[a * 2], path[b * 2 + 1] - path[a * 2 + 1]];
      const long = upright ? 0 : Math.hypot(dx, dy);
      const [ox, oy] = c > last ? [0, 0] : long ? [(-dy / long) * half, (dx / long) * half] : [0, half];
      const [x, y] = [path[c * 2], path[c * 2 + 1]];
      p.setXYZ(c * 2, (x - ox) / width, y - oy, 0.03);
      p.setXYZ(c * 2 + 1, (x + ox) / width, y + oy, 0.03);
    }
    p.needsUpdate = true;
  }

  const turfLine = fine.heights.at(-1);
  write(top, (i) => [turfLine[i], -LEDGE, turfLine[i], -LEDGE - 5]);
  // What no edition had reached was never dug, whatever the date, so its face does not move.
  write(front, (i) => [FLOOR, 0.01, fine.undug[i], 0.01]);

  const end = { x: 0, y: 0 };
  function pose() {
    uniforms.uCut.value = now.cut;
    const k = Math.floor(now.cut);
    const [from, to] = [ground.ends[k], ground.ends[Math.min(k + 1, ground.count - 1)]];
    const known = (from + (to - from) * (now.cut - k)) * fine.parts;
    const all = known >= fine.columns - 1;
    // While a layer is on its way back, the ledge rises behind it to meet the wall, or the bog
    // would show through the gap.
    const part = Math.min((now.cut - k) / 0.35, 1);
    const behind = Math.min(k + part * part * (3 - 2 * part), ground.count - 1);
    write(floor, (i) => [
      Math.max(level(now.cut, i), fine.undug[i]),
      0.01,
      Math.max(level(Math.max(behind, now.cut), i), fine.undug[i]),
      -LEDGE,
    ]);
    const last = all ? columns - 1 : Math.floor(known) + 1;
    for (let c = 0; c < columns; c++) {
      const i = Math.min(at(c), Math.floor(known));
      path[c * 2] = (all ? unit(c) : Math.min(unit(c), columnX(known, fine.columns))) * width;
      path[c * 2 + 1] = level(now.cut, i);
    }
    const dot = VIEW / canvas.clientHeight; // one point of the screen, in world units
    ribbon(glow, 0.2, last, true);
    ribbon(line, 2.1 * dot, last);
    Object.assign(end, { x: path[last * 2], y: path[last * 2 + 1] });

    const column = now.column * fine.parts;
    const i = Math.min(Math.floor(column), fine.columns - 1);
    const mix = column - i;
    const y = level(now.cut, i) * (1 - mix) + level(now.cut, Math.min(i + 1, fine.columns - 1)) * mix;
    tool.position.set(columnX(now.column, n) * width, y - BITE, 0);
    tool.rotation.y = 0.3 + turn.now;
    uniforms.uTool.value.set(tool.position.x, tool.position.y);
    uniforms.uKnown.value = all ? 99 : end.x;
    // Less of the morning reaches the bottom of the hole.
    sun.intensity = 1.6 + 0.8 * (now.cut / Math.max(ground.count - 1, 1));

    camera.position.set(
      now.tilt * 1.3,
      centre + Math.sin(PITCH) * distance + now.lift * 0.5,
      Math.cos(PITCH) * distance,
    );
    camera.lookAt(0, centre, 0);
  }

  const point = new Vector3();
  function project(x, y, z) {
    point.set(x, y, z).project(camera);
    return {
      x: ((point.x + 1) / 2) * canvas.clientWidth,
      y: ((1 - point.y) / 2) * canvas.clientHeight,
    };
  }

  let frame = 0;
  let visible = true;
  let before = 0;
  let busy = false;
  let skip = false;
  function tick(time) {
    frame = 0;
    // Swaying needs only every other frame. Digging gets them all.
    skip = !skip && !busy && !calm;
    if (skip) return wake();
    const dt = Math.min((time - before) / 1000, 0.05) || 0.016;
    before = time;
    let moving = false;
    for (const key of ["cut", "column", "tilt", "lift"]) {
      const gap = target[key] - now[key];
      if (Math.abs(gap) < 0.002 || still) now[key] = target[key];
      else {
        now[key] += gap * (1 - Math.exp(-dt * (held ? 22 : 8)));
        moving = true;
      }
    }
    // A real one is pressed straight down, then turned half a circle to fill. So it turns on arriving.
    if (!moving && !held && Math.abs(now.cut - turn.rested) > 0.5) {
      turn.rested = now.cut;
      if (!still) turn.target += Math.PI;
    }
    if (Math.abs(turn.target - turn.now) > 0.003) {
      turn.now += (turn.target - turn.now) * (1 - Math.exp(-dt * 4.5));
      moving = true;
    }
    pose();
    if (!calm) blow(time / 1000, dt);
    renderer.render(scene, camera);
    const handle = tool.position;
    onframe({
      handle: project(handle.x, handle.y + toolHeight * 0.93, handle.z),
      ledge: project(handle.x, handle.y + BITE, 0),
      level: project(-width / 2, path[MARGIN * 2 + 1], 0).y,
      end: uniforms.uKnown.value === 99 ? null : project(end.x, end.y, 0),
      years: ground.days.flatMap((d, k) =>
        ground.newYear[k] ? [{ year: d.slice(0, 4), ...project(-width / 2, fine.heights[k][MARGIN], 0) }] : [],
      ),
    });
    busy = moving;
    if (moving || !calm) wake();
  }
  function wake() {
    if (!frame && visible) frame = requestAnimationFrame(tick);
  }

  function resize() {
    const [w, h] = [canvas.clientWidth, canvas.clientHeight];
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2, Math.sqrt(CLEAREST / (w * h))));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    width = (VIEW * w) / h;
    land.scale.x = width;
    plant();
    wake();
  }
  const sizes = new ResizeObserver(resize);
  sizes.observe(canvas);
  const watcher = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    wake();
  });
  watcher.observe(canvas);
  resize();

  return {
    calm(on) {
      calm = on;
      wake();
    },
    // held: a hand is on the corer, so it keeps up with the hand and does not turn yet.
    set(cut, column, hand = false) {
      held = hand;
      Object.assign(target, { cut, column });
      busy = true;
      wake();
    },
    look(x, y) {
      Object.assign(target, { tilt: x, lift: y });
      wake();
    },
    // World height on the cut face under a point on the canvas.
    height(y) {
      const ray = new Vector3(0, 1 - (y / canvas.clientHeight) * 2, 0.5).unproject(camera);
      const from = camera.position;
      ray.sub(from).normalize();
      return from.y + ray.y * (-from.z / ray.z);
    },
    destroy() {
      cancelAnimationFrame(frame);
      sizes.disconnect();
      watcher.disconnect();
      renderer.dispose();
    },
  };
}
