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
try { renderer = new THREE.WebGLRenderer({ canvas: document.querySelector('canvas'), antialias: true, alpha: true, preserveDrawingBuffer: false }); }
catch (e) { fail('Браузер не поддерживает WebGL, модель показать нельзя'); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(20, 1, 0.05, 20);
const ctl = new OrbitControls(cam, renderer.domElement);
0&&Object.assign(ctl, { enableDamping: true, enablePan: false, minDistance: 0.7, maxDistance: 6, minPolarAngle: 0.5, maxPolarAngle: 2.0, autoRotateSpeed: 1.6 });

const sun = new THREE.DirectionalLight(0xffffff, 2.4);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 2.5;
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.004;
Object.assign(sun.shadow.camera, { left: -.85, right: .85, top: .5, bottom: -1.25, near: .1, far: 5 });
const fill = new THREE.HemisphereLight(0xffffff, 0x8a8078, 0.9);
sun.target.position.set(0, -.18, -.12);
scene.add(sun, sun.target, fill);
const lights = [[-1.0, 1.0, 1.5], [1.2, .9, 1.2], [0, -.55, 1.5], [-1.7, .5, -.2]];
let li = 0;
let dirty = 3;                            // frames still to draw when nothing is moving
sun.shadow.autoUpdate = true;           // the figure is static, so shadows are redrawn only with the light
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
#elif KIND == 4
  float ndv = abs(dot(normalize(vNormal), normalize(vViewPosition)));
  float qh = vObj.x * .5 + vObj.y + vObj.z * .7, wh = fwidth(qh * 260.0), lh = abs(fract(qh * 260.0) - .5) * 2.0;
  float dh = smoothstep(.98, .50, tone) * .55 + smoothstep(.62, .30, ndv) * .35;
  float hh = (1.0 - smoothstep(dh - wh, dh + wh, lh)) * step(.04, dh); hh = mix(hh, dh * .8, smoothstep(.6, 1.4, wh));
  float lw = fwidth(ndv); hh = max(hh, 1.0 - smoothstep(.20, .20 + max(lw, .06), ndv));
  inkc = mix(min(diffuseColor.rgb, vec3(.965)), vec3(.012), clamp(hh, 0., 1.) * .95);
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
const kinds = { skin: 0, shirt: 0, eye: 1, coat: 1, collar: 1, cap: 1, cap_top: 1, cord: 1, hair: 2, ink: 2, metal: 3, hand: 4, shirt_cuff: 0, teeth: 1 };
function dress(m) {
  const kind = kinds[m.name] ?? 1;
  m.defines = { ...m.defines, KIND: kind };
  m.side = kind === 2 || m.name === 'coat' || m.name === 'teeth' ? THREE.DoubleSide : THREE.FrontSide;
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
  side: THREE.BackSide, uniforms: { uRes: { value: size }, uW: { value: 2.2 }, uB: { value: .0004 } },
  vertexShader: `#include <common>
    #include <morphtarget_pars_vertex>
    #include <skinning_pars_vertex>
    uniform vec2 uRes; uniform float uW, uB; void main(){
    #include <beginnormal_vertex>
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <morphinstance_vertex>
    #include <morphtarget_vertex>
    #include <skinning_vertex>
    vec4 p = projectionMatrix * modelViewMatrix * vec4(transformed,1.);
    vec3 n = normalize(normalMatrix * objectNormal); vec2 d = normalize((projectionMatrix * vec4(n,0.)).xy + 1e-5); p.xy += d * uW * 2. / uRes * p.w; p.z += uB * p.w; gl_Position = p; }`,
  fragmentShader: 'void main(){ gl_FragColor = vec4(.03,.025,.027,1.); }',
});
const outlines = [], mats = new Set();


export { THREE, renderer, scene, cam, ctl, sun, fill, uni, dress, outline, outlines, mats, size, GLTFLoader, MeshoptDecoder, U };
