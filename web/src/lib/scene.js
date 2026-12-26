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
import { columnX, RAMP, surface, TOP, VIEW } from "./ground.js";
import { ACROSS, GRAIN, grain, gust, NOISE, sway } from "./wind.js";

const LEDGE = 2.3; // how far the later layers step back
const FLOOR = -16;
const FOV = 24;
const PITCH = 0.2;

const common = /* glsl */ `
  uniform float uCut, uCount, uStep, uKnown;
  uniform vec2 uTool;
  vec3 ramp(float age) {
    vec3 c[5];
    ${RAMP.map((c, i) => `c[${i}] = vec3(${c.map((v) => (v / 255).toFixed(4)).join(", ")});`).join("\n    ")}
    float at = clamp(age, 0.0, 0.9999) * 4.0;
    int i = int(at);
    return i == 0 ? mix(c[0], c[1], fract(at)) : i == 1 ? mix(c[1], c[2], fract(at))
      : i == 2 ? mix(c[2], c[3], fract(at)) : mix(c[3], c[4], fract(at));
  }
  ${NOISE}
  // Peat is matted plant fibre, so the grain runs along the layers.
  // Bent and turned a little at each scale, or the grid it is made on shows through.
  float peat(vec2 p) {
    p += 0.35 * vec2(noise(p * 0.9), noise(p * 0.9 + 31.0));
    mat2 turn = mat2(0.985, 0.17, -0.17, 0.985);
    return 0.4 * noise(p * vec2(0.9, 9.0)) + 0.3 * noise(turn * p * vec2(4.3, 27.0) + 7.0)
         + 0.3 * noise(transpose(turn) * p * vec2(31.0, 47.0) + 19.0);
  }
  vec3 mossy(vec2 p) {
    p += 0.2 * vec2(noise(p * 2.7), noise(p * 2.7 + 9.0));
    float n = 0.35 * noise(p * vec2(1.7, 1.1)) + 0.4 * noise(p * vec2(9.0, 6.0)) + 0.25 * noise(p * vec2(33.0, 17.0));
    vec3 c = mix(vec3(0.29, 0.34, 0.13), vec3(0.41, 0.27, 0.15), smoothstep(0.5, 0.72, n));
    return c * (0.6 + 0.8 * n);
  }`;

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

export function createScene(canvas, ground, { base, still, onframe }) {
  let calm = still;
  const n = ground.periods.length;
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.outputColorSpace = SRGBColorSpace;
  const scene = new Scene();
  const camera = new PerspectiveCamera(FOV, 1, 1, 80);
  const distance = VIEW / 2 / Math.tan((FOV * Math.PI) / 360);
  const centre = -(0.5 - TOP) * VIEW;

  // One column beyond the data at each side, so the ground runs off both edges of the screen.
  const columns = n + 2;
  const at = (c) => Math.min(Math.max(c - 1, 0), n - 1);
  const unit = (c) => (c === 0 ? -0.66 : c === columns - 1 ? 0.66 : columnX(c - 1, n));

  const grit = new DataTexture(grain, GRAIN, GRAIN, RedFormat);
  grit.wrapS = grit.wrapT = RepeatWrapping;
  grit.minFilter = grit.magFilter = LinearFilter;
  grit.needsUpdate = true;
  const uniforms = {
    uGrain: { value: grit },
    uCut: { value: ground.count - 1 },
    uCount: { value: ground.count },
    uStep: { value: ground.step },
    uKnown: { value: 99 }, // how far across anything was known
    uTool: { value: new Vector2() },
  };

  // Every layer's cut face in one mesh. The shader moves the later ones back.
  const position = [], layer = [], edge = [], year = [], index = [];
  for (let k = 0; k < ground.count; k++) {
    for (let c = 0; c < columns - 1; c++) {
      const [a, b] = [at(c), at(c + 1)];
      // One column past the last known one. The undug ground is drawn over it, with a clean edge.
      if (a > ground.ends[k]) continue;
      const v = position.length / 3;
      for (const [cc, i] of [[c, a], [c + 1, b]]) {
        const top = ground.heights[k][i];
        const below = k > ground.starts[i] ? ground.heights[k - 1][i] : top - ground.step * 2;
        position.push(unit(cc), below, 0, unit(cc), top, 0);
        layer.push(k, k);
        edge.push(0, 1);
        year.push(+ground.newYear[k], +ground.newYear[k]);
      }
      index.push(v, v + 2, v + 1, v + 1, v + 2, v + 3);
    }
  }
  const faces = new BufferGeometry();
  faces.setAttribute("position", new BufferAttribute(new Float32Array(position), 3));
  faces.setAttribute("aLayer", new BufferAttribute(new Float32Array(layer), 1));
  faces.setAttribute("aEdge", new BufferAttribute(new Float32Array(edge), 1));
  faces.setAttribute("aYear", new BufferAttribute(new Float32Array(year), 1));
  faces.setIndex(index);
  const wall = new Mesh(
    faces,
    material(
      uniforms,
      `attribute float aLayer, aEdge, aYear; uniform float uCut;
       varying float vLayer, vEdge, vYear, vBack; varying vec3 vAt;
       void main() {
         vLayer = aLayer; vEdge = aEdge; vYear = aYear;
         vBack = smoothstep(0.0, 1.0, aLayer - uCut);
         vec4 at = modelMatrix * vec4(position.xy, -vBack * ${LEDGE.toFixed(2)}, 1.0);
         vAt = at.xyz;
         gl_Position = projectionMatrix * viewMatrix * at;
       }`,
      `varying float vLayer, vEdge, vYear, vBack; varying vec3 vAt;
       void main() {
         vec3 c = ramp(1.0 - vLayer / max(uCount - 1.0, 1.0));
         c *= 0.7 + 0.62 * peat(vAt.xy);
         float w = fwidth(vEdge);
         c += vec3(1.0, 0.9, 0.76) * (vYear > 0.5 ? 0.3 : 0.07) * smoothstep(1.0 - 1.6 * w, 1.0, vEdge);
         // The wall behind the ledge is in shade, deepest where it meets the ledge.
         float above = (vLayer - uCut) * uStep;
         c *= mix(1.0, 0.3 + 0.34 * smoothstep(0.0, 2.4, above), vBack);
         c *= 1.08 - 0.012 * vAt.x;
         gl_FragColor = vec4(c, 1.0);
       }`,
    ),
  );
  wall.frustumCulled = false;

  const plain = `varying vec3 vAt; varying float vEdge; attribute float aEdge;
    void main() { vEdge = aEdge; vec4 at = modelMatrix * vec4(position, 1.0); vAt = at.xyz;
      gl_Position = projectionMatrix * viewMatrix * at; }`;
  const undug = material(
    uniforms,
    plain,
    `varying vec3 vAt; void main() {
       gl_FragColor = vec4(vec3(0.118, 0.082, 0.09) * (0.72 + 0.6 * peat(vAt.xy * 0.8)), 1.0); }`,
  );
  const front = strip(columns, undug);
  const back = strip(columns, undug);
  const floor = strip(
    columns,
    material(
      uniforms,
      plain,
      `varying vec3 vAt; varying float vEdge; void main() {
         float age = 1.0 - uCut / max(uCount - 1.0, 1.0);
         float n = 0.5 * noise(vAt.xz * vec2(2.1, 1.3)) + 0.5 * noise(vAt.xz * vec2(15.0, 6.0));
         vec3 c = mix(ramp(age) * 1.3 * (0.62 + 0.72 * n), mossy(vAt.xz), smoothstep(0.05, 0.0, age));
         c = mix(c, vec3(0.118, 0.082, 0.09) * (0.9 + 0.5 * n), smoothstep(uKnown, uKnown + 0.25, vAt.x));
         c *= mix(1.0, 0.45, smoothstep(0.3, 1.0, vEdge) * smoothstep(0.0, 0.03, age));
         c *= 0.45 + 0.55 * smoothstep(0.1, 0.75, length((vAt.xz - uTool) * vec2(1.0, 0.8) - vec2(0.2, 0.0)));
         gl_FragColor = vec4(c, 1.0); }`,
    ),
  );
  const top = strip(
    columns,
    material(
      uniforms,
      plain,
      `varying vec3 vAt; varying float vEdge; void main() {
         gl_FragColor = vec4(mossy(vAt.xz), 1.0 - smoothstep(0.1, 0.75, vEdge)); }`,
      { transparent: true, depthWrite: false },
    ),
  );
  const gold = (alpha) =>
    material(
      uniforms,
      plain,
      `varying float vEdge; void main() {
         float across = 1.0 - abs(vEdge * 2.0 - 1.0);
         gl_FragColor = vec4(0.949, 0.71, 0.114, ${alpha}); }`,
      { transparent: true, depthWrite: false },
    );
  const glow = strip(columns, gold("0.3 * across * across"));
  const line = strip(columns, gold("smoothstep(0.0, 0.35, across)"));

  const land = new Group();
  land.add(back, wall, front, floor, top, glow, line);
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
  const now = { ...target, turn: 0 };

  function write(mesh, fn) {
    const p = mesh.geometry.attributes.position;
    for (let c = 0; c < columns; c++) {
      const [y0, z0, y1, z1] = fn(at(c), c);
      p.setXYZ(c * 2, unit(c), y0, z0);
      p.setXYZ(c * 2 + 1, unit(c), y1, z1);
    }
    p.needsUpdate = true;
  }

  write(back, (i) => [FLOOR, -LEDGE + 0.02, ground.heights[ground.starts[i]][i], -LEDGE + 0.02]);
  write(top, (i) => [newest[i], -LEDGE, newest[i], -LEDGE - 5]);

  function pose() {
    uniforms.uCut.value = now.cut;
    const known = ground.ends[Math.round(now.cut)];
    write(front, (i) => {
      const first = ground.starts[i] <= now.cut ? ground.heights[ground.starts[i]][i] : Infinity;
      return [FLOOR, 0.01, Math.min(first, surface(ground, now.cut, i)), 0.01];
    });
    write(floor, (i) => {
      const y = surface(ground, now.cut, i);
      return [y, 0, y, -LEDGE];
    });
    const ribbon = (half) => (i, c) => {
      const on = i <= known && !(c === columns - 1 && known < n - 1);
      const y = surface(ground, now.cut, Math.min(i, known));
      return [y - (on ? half : 0), 0.03, y + (on ? half : 0), 0.03];
    };
    write(glow, ribbon(0.32));
    write(line, ribbon(0.035));

    const i = Math.floor(now.column);
    const next = Math.min(i + 1, n - 1);
    const mix = now.column - i;
    const y = surface(ground, now.cut, i) * (1 - mix) + surface(ground, now.cut, next) * mix;
    tool.position.set(columnX(now.column, n) * width, y - 0.75, -LEDGE * 0.42);
    tool.rotation.y = now.turn;
    uniforms.uTool.value.set(tool.position.x, tool.position.z);
    uniforms.uKnown.value = known < n - 1 ? columnX(known, n) * width : 99;
    // Less of the morning reaches the bottom of the hole.
    sun.intensity = 1.1 + 1.3 * (now.cut / Math.max(ground.count - 1, 1));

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
        now[key] += gap * (1 - Math.exp(-dt * (key === "cut" ? 9 : 7)));
        moving = true;
      }
    }
    // Pressed down closed, then turned half a circle to fill. So the turn follows the depth.
    now.turn = still ? 0 : (ground.count - 1 - now.cut) * (Math.PI / Math.max(ground.count / 6, 1));
    pose();
    if (!calm) blow(time / 1000, dt);
    renderer.render(scene, camera);
    const handle = tool.position;
    onframe({
      handle: project(handle.x, handle.y + toolHeight * 0.93, handle.z),
      ledge: project(handle.x, handle.y + 0.75, 0),
      years: ground.days.flatMap((d, k) =>
        ground.newYear[k] ? [{ year: d.slice(0, 4), ...project(-width / 2, ground.heights[k][0], 0) }] : [],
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
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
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
    set(cut, column) {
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
