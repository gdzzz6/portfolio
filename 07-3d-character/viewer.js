import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const U = 0.115;                       // one model unit (distance between the eyes) in metres
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fail = t => { $('#msg').textContent = t; $('#bar').hidden = true; };

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#c'), antialias: true, alpha: true, preserveDrawingBuffer: false }); }
catch (e) { fail('Браузер не поддерживает WebGL, модель показать нельзя'); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(20, 1, 0.05, 20);
const ctl = new OrbitControls(cam, renderer.domElement);
Object.assign(ctl, { enableDamping: true, enablePan: false, minDistance: 0.7, maxDistance: 6, minPolarAngle: 0.5, maxPolarAngle: 2.0, autoRotateSpeed: 1.6 });

const sun = new THREE.DirectionalLight(0xffffff, 2.4);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 2.5;
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.004;
Object.assign(sun.shadow.camera, { left: -.6, right: .6, top: .6, bottom: -.7, near: .1, far: 4 });
const fill = new THREE.HemisphereLight(0xffffff, 0x8a8078, 0.9);
sun.target.position.set(0, -.18, -.12);
scene.add(sun, sun.target, fill);
const lights = [[-1.0, 1.0, 1.5], [1.2, .9, 1.2], [0, -.55, 1.5], [-1.7, .5, -.2]];
let li = 0;
let dirty = 3;                            // frames still to draw when nothing is moving
sun.shadow.autoUpdate = false;           // the figure is static, so shadows are redrawn only with the light
const setLight = i => { sun.position.set(...lights[i]); sun.shadow.needsUpdate = true; dirty = 3; };
setLight(0);

const uni = { uInk: { value: 1 }, uTime: { value: 0 }, uWind: { value: still ? 0 : 1 } };

// Ink look: paper-white parts are shaded with hatching, cloth keeps its colours, hair is solid black with cut highlights.
const inkGLSL = `
float tone = dot(reflectedLight.directDiffuse + reflectedLight.indirectDiffuse, vec3(.333)) / max(.02, dot(diffuseColor.rgb, vec3(.333)));
vec3 inkc;
#if KIND == 0
  vec2 fp = vec2(abs(vObj.x), vObj.y) / .115;            // face features are drawn already: keep hatching off lips and lids
  float free = smoothstep(.8, 1.2, length((fp - vec2(0., -1.05)) / vec2(.5, .17))) * smoothstep(.8, 1.2, length((fp - vec2(.45, .0)) / vec2(.5, .42)));
  free *= smoothstep(.8, 1.2, length((fp - vec2(0., -.4)) / vec2(.42, .62)));
  if (fp.y < -1.2) free *= smoothstep(.02, .42, fp.x);     // lines would run along the chin here and merge into a blot
  tone = mix(1.2, tone, vObj.z > -.1 ? free : 1.);
  float ax = sqrt(vObj.x * vObj.x + .0006);
  float q = ax * .8 + vObj.y - vObj.z * .55;
  float q2 = ax * .8 - vObj.y - vObj.z * .3;
  float f = 235.0, w = fwidth(q * f), w2 = fwidth(q2 * f);
  float l1 = abs(fract(q * f) - .5) * 2.0, l2 = abs(fract(q2 * f) - .5) * 2.0;
  float d1 = smoothstep(.90, .45, tone) * .50, d2 = smoothstep(.66, .38, tone) * .55;
  float h = 1.0 - smoothstep(d1 - w, d1 + w, l1) * step(.02, d1) - step(d1, .02);
  h = max(h, 1.0 - smoothstep(d2 - w2, d2 + w2, l2) * step(.02, d2) - step(d2, .02));
  h = mix(h, max(d1, d2) , smoothstep(.55, 1.3, w));
  inkc = mix(diffuseColor.rgb, min(diffuseColor.rgb, vec3(.012)), clamp(h, 0., 1.) * .93);
#elif KIND == 1
  inkc = diffuseColor.rgb * mix(.62, 1.28, smoothstep(.25, .95, tone));
#elif KIND == 2
  float sp = dot(reflectedLight.directSpecular, vec3(.333));
  float strand = fract(sin(floor(vStrand * 260.0) * 12.9898) * 43758.5453);
  inkc = diffuseColor.rgb * 1.1 * smoothstep(.1, .6, tone) + vec3(.004) + smoothstep(.05, .13, sp) * step(.80, strand) * .30;
#else
  inkc = outgoingLight;
#endif
outgoingLight = mix(outgoingLight, inkc, uInk);
#include <opaque_fragment>`;
const kinds = { skin: 0, shirt: 0, eye: 1, coat: 1, collar: 1, cap: 1, cap_top: 1, cord: 1, hair: 2, ink: 2, metal: 3 };
function dress(m) {
  const kind = kinds[m.name] ?? 1;
  m.defines = { ...m.defines, KIND: kind };
  m.side = kind === 2 || m.name === 'coat' ? THREE.DoubleSide : THREE.FrontSide;
  m.envMapIntensity = kind === 3 ? 1.5 : kind === 2 ? .45 : .5;
  for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 8;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uni);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      varying vec3 vObj; varying float vStrand; uniform float uTime, uWind;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      vObj = position; vStrand = 0.;
      #if KIND == 2 && defined(USE_MAP)
        vStrand = uv.x; float k = uv.y; k = k * k * uWind;
        transformed.x += k * .0045 * sin(uTime * 1.3 + position.y * 14. + position.z * 9.);
        transformed.z += k * .0040 * sin(uTime * 1.05 + position.x * 16.);
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vObj; varying float vStrand; uniform float uInk;`)
      .replace('#include <opaque_fragment>', inkGLSL);
  };
  m.customProgramCacheKey = () => 'k' + kind + !!m.map;
}
const size = new THREE.Vector2();
const outline = new THREE.ShaderMaterial({
  side: THREE.BackSide, uniforms: { uRes: { value: size }, uW: { value: 2.2 } },
  vertexShader: `uniform vec2 uRes; uniform float uW; void main(){ vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.);
    vec3 n = normalize(normalMatrix * normal); vec2 d = normalize((projectionMatrix * vec4(n,0.)).xy + 1e-5); p.xy += d * uW * 2. / uRes * p.w; p.z += .0004 * p.w; gl_Position = p; }`,
  fragmentShader: 'void main(){ gl_FragColor = vec4(.03,.025,.027,1.); }',
});
const outlines = [], mats = new Set();

// ---- camera
const at = (x, y, z) => new THREE.Vector3(x * U, y * U, z * U);
const views = { front: [0, .0, -1.35, 7.7, 5.9], quarter: [.62, .03, -1.45, 8.0, 6.6], side: [1.5, .02, -1.45, 8.2, 6.4], back: [Math.PI, .05, -1.5, 8.2, 7.2], face: [.12, .0, -.45, 3.3, 3.0] };
let fly = null;
function pose(name) {
  const [a, e, y, h, w] = views[name], k = Math.tan(cam.fov * Math.PI / 360) * 2;
  const pad = 1 + 130 / innerHeight * .55;                        // room for the control bar
  const d = Math.max(h * pad / k, w / (k * cam.aspect)) * U;
  const t = at(0, y - (pad - 1) * h * .42, name === 'face' ? 0 : -.9);
  return { t, p: t.clone().add(new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d)) };
}
function go(name, now) {
  const { t, p } = pose(name); view = name;
  if (now || still) { ctl.target.copy(t); cam.position.copy(p); fly = null; dirty = 3; return; }
  const s = o => new THREE.Spherical().setFromVector3(o), a = s(cam.position.clone().sub(ctl.target)), b = s(p.clone().sub(t));
  b.theta = a.theta + Math.atan2(Math.sin(b.theta - a.theta), Math.cos(b.theta - a.theta));
  fly = { k: 0, a, b, t0: ctl.target.clone(), t };
}
let view = 'front', touched = false;
function resize() {
  const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  dirty = 3; renderer.getDrawingBufferSize(size); outline.uniforms.uW.value = 1.9 * renderer.getPixelRatio();
  if (!touched) go(view, true);
}
addEventListener('resize', resize);
ctl.addEventListener('start', () => { fly = null; touched = true; });

// ---- modes
function mode(m) {
  uni.uInk.value = m === 'ink' ? 1 : 0;
  renderer.toneMapping = m === 'pbr' ? THREE.NeutralToneMapping : THREE.NoToneMapping;
  for (const o of outlines) o.visible = m === 'ink';
  for (const x of mats) { x.wireframe = m === 'wire'; x.needsUpdate = true; }
  dirty = 3;
}
const press = (sel, b) => $$(sel).forEach(x => x.setAttribute('aria-pressed', x === b));
$$('[data-mode]').forEach(b => b.onclick = () => { press('[data-mode]', b); mode(b.dataset.mode); });
$$('[data-view]').forEach(b => b.onclick = () => { touched = false; spin(false); go(b.dataset.view); });
$$('button[data-bg]').forEach(b => b.onclick = () => { press('button[data-bg]', b); document.body.dataset.bg = b.dataset.bg; });
const spin = v => { ctl.autoRotate = v; $('#spin').setAttribute('aria-pressed', v); };
$('#spin').onclick = () => { fly = null; touched = true; spin(!ctl.autoRotate); };
$('#light').onclick = () => setLight(li = (li + 1) % lights.length);
$('#c').addEventListener('keydown', e => {
  const d = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.08], ArrowDown: [0, .08] }[e.key]; if (!d) return;
  e.preventDefault(); touched = true; fly = null;
  const s = new THREE.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)); s.theta += d[0]; s.phi = Math.min(2, Math.max(.5, s.phi + d[1]));
  cam.position.setFromSpherical(s).add(ctl.target); dirty = 3;
});

// ---- load
const BYTES = 4495808;
new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load('character.glb', g => {
  const add = [];
  g.scene.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    if (!mats.has(o.material)) { mats.add(o.material); dress(o.material); }
    if (/^(skin|coat|collar|shirt|cap|cap_top|metal)$/.test(o.material.name)) add.push(o);
  });
  for (const o of add) { const m = new THREE.Mesh(o.geometry, outline); o.add(m); outlines.push(m); }
  scene.add(g.scene); resize(); go('front', true); mode('ink');
  $('#load').remove(); $('nav').hidden = false; document.body.dataset.ready = 1;
  const clock = new THREE.Timer();
  renderer.setAnimationLoop(t => {
    clock.update(t); const dt = Math.min(.05, clock.getDelta()); uni.uTime.value += dt;
    if (fly) {
      fly.k = Math.min(1, fly.k + dt / 1.1); const e = 1 - (1 - fly.k) ** 3, L = THREE.MathUtils.lerp, s = new THREE.Spherical(L(fly.a.radius, fly.b.radius, e), L(fly.a.phi, fly.b.phi, e), L(fly.a.theta, fly.b.theta, e));
      ctl.target.lerpVectors(fly.t0, fly.t, e); cam.position.setFromSpherical(s).add(ctl.target); if (fly.k === 1) fly = null;
    }
    if (ctl.update(dt)) dirty = 3;
    if (!still || dirty-- > 0) renderer.render(scene, cam);
  });
}, e => { $('#bar i').style.width = Math.min(100, e.loaded / BYTES * 100) + '%'; }, e => { console.error(e); fail('Не удалось загрузить модель. Обновите страницу'); });
