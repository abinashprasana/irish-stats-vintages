// The bog oak at the bottom of the page. It turns a little as you pass, or as far as you drag it.
import {
  Box3,
  DirectionalLight,
  Group,
  HemisphereLight,
  PerspectiveCamera,
  Scene,
  Vector3,
  WebGLRenderer,
} from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { dress } from "./dress.js";

export function createRelic(canvas, url, onready) {
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
  const scene = new Scene();
  const camera = new PerspectiveCamera(26, 1, 0.1, 50);
  camera.position.set(0, 1.15, 6.5);
  camera.lookAt(0, 0.05, 0);
  scene.add(new HemisphereLight(0xf4f6f2, 0x5d605b, 1.35));
  const sun = new DirectionalLight(0xfff3dc, 2.3);
  sun.position.set(-5, 5, 4);
  const rim = new DirectionalLight(0xcfe0ea, 1.6);
  rim.position.set(5, 2, -4);
  scene.add(sun, rim);
  const stand = new Group();
  scene.add(stand);
  let turn = 0;
  let aim = 0;
  let frame = 0;
  function tick() {
    frame = 0;
    turn += (aim - turn) * 0.12;
    stand.rotation.y = turn;
    renderer.render(scene, camera);
    if (Math.abs(aim - turn) > 0.001) wake();
  }
  const wake = () => (frame ||= requestAnimationFrame(tick));
  new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(url, ({ scene: model }) => {
    dress(model, { metalness: 0, roughness: 0.78 });
    const box = new Box3().setFromObject(model);
    const mid = box.getCenter(new Vector3());
    const scale = 2.9 / box.getSize(new Vector3()).x;
    model.scale.setScalar(scale);
    model.position.copy(mid).multiplyScalar(-scale);
    stand.add(model);
    wake();
    onready();
  });
  const sizes = new ResizeObserver(() => {
    const [w, h] = [canvas.clientWidth, canvas.clientHeight];
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    wake();
  });
  sizes.observe(canvas);
  return {
    turn(to) {
      aim = to;
      wake();
    },
    destroy() {
      cancelAnimationFrame(frame);
      sizes.disconnect();
      renderer.dispose();
    },
  };
}
