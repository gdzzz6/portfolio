import { THREE, renderer, scene, cam, sun, uni, dress, outline, outlines, mats, size, GLTFLoader, U } from './scene.js';
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const [rig, sp, g] = await Promise.all([fetch('rig.json').then(r => r.json()), fetch('speech.json').then(r => r.json()), new GLTFLoader().loadAsync('character_rigged.glb')]);
g.scene.updateMatrixWorld(true);
const bones = {}, rest = {}, morphs = [], add = [];
g.scene.traverse(o => {
  if (o.isBone) { bones[o.name] = o; rest[o.name] = o.getWorldQuaternion(Q()); }
  if (!o.isMesh) return;
  o.castShadow = o.receiveShadow = true; o.frustumCulled = false;
  if (!mats.has(o.material)) { mats.add(o.material); dress(o.material); }
  if (o.morphTargetDictionary) morphs.push(o);
  if (/^(skin|coat|collar|shirt|cap|cap_top|metal|hand|shirt_cuff)$/.test(o.material.name)) add.push(o);
});
const outH = outline.clone(); outH.uniforms.uRes = outline.uniforms.uRes; outH.uniforms.uW = outline.uniforms.uW; outH.uniforms.uB.value = .00004;
for (const o of add) { const m = new THREE.SkinnedMesh(o.geometry, o.material.name === 'hand' ? outH : outline); m.bind(o.skeleton, o.bindMatrix); m.frustumCulled = false; if (o.morphTargetInfluences) { m.morphTargetDictionary = o.morphTargetDictionary; m.morphTargetInfluences = o.morphTargetInfluences; } o.parent.add(m); outlines.push(m); }
scene.add(g.scene);
const parentOf = n => { const p = bones[n].parent; return p && bones[p.name] ? p.name : null; };
const D = {};                                   // global delta rotation of every bone relative to the rest pose
function setD(n, d) {
  D[n] = d; const p = parentOf(n), Rp = p ? rest[p] : bones[n].parent.getWorldQuaternion(Q()), Dp = p ? D[p] : Q();
  bones[n].quaternion.copy(Dp.clone().multiply(Rp).invert().multiply(d).multiply(rest[n]));
}
const basis = (a, b) => { a = a.clone().normalize(); b = b.clone().addScaledVector(a, -b.dot(a)).normalize(); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(a, b, a.clone().cross(b))); };
const map = (a, b, a2, b2) => basis(a2, b2).multiply(basis(a, b).invert());
const arr = v => V3(...v);
const ax = (v, a) => Q().setFromAxisAngle(v, a);

function arm(s, p, chestD) {
  const r = rig[s], sg = s === 'l' ? 1 : -1, m = v => V3(v[0] * sg, v[1], v[2]), C = V3(0, -8.5, -1.7);
  const S0 = arr(r.S), E0 = arr(r.E), W0 = arr(r.W), rot = v => v.clone().sub(C).applyQuaternion(chestD).add(C);
  const S = rot(S0), a = S0.distanceTo(E0), b = E0.distanceTo(W0); let W = m(p.w);
  let d = W.clone().sub(S); const L = Math.min(d.length(), (a + b) * .985); d.normalize(); W = S.clone().addScaledVector(d, L);
  const ca = (a * a + L * L - b * b) / (2 * a * L), pole = m(p.pole || [.9, -1, -.55]); pole.addScaledVector(d, -pole.dot(d)).normalize();
  const E = S.clone().addScaledVector(d, a * ca).addScaledVector(pole, a * Math.sqrt(Math.max(0, 1 - ca * ca)));
  const u = E.clone().sub(S).normalize(), f = W.clone().sub(E).normalize(), n = u.clone().cross(f).normalize();
  const fwd = V3(0, 0, 1), u0 = E0.clone().sub(S0).normalize(), f0 = W0.clone().sub(E0).normalize();
  setD('armU_' + s, map(u0, u0.clone().cross(fwd), u, n));
  const df = map(f0, f0.clone().cross(fwd), f, n);
  let hf = m(p.f).normalize(); const bend = hf.angleTo(f), lim = .72; if (bend > lim) hf = f.clone().applyQuaternion(ax(f.clone().cross(hf).normalize(), lim));   // wrists never bend past ~40 degrees
  const dh = map(arr(r.F), arr(r.N), hf, m(p.n));
  // forearm takes part of the hand's twist
  const rel = dh.clone().multiply(df.clone().invert()), pr = V3(rel.x, rel.y, rel.z).dot(f); const tw = new THREE.Quaternion(f.x * pr, f.y * pr, f.z * pr, rel.w).normalize(); if (tw.w < 0) tw.set(-tw.x, -tw.y, -tw.z, -tw.w);
  setD('armF_' + s, Q().slerp(tw, .6).multiply(df)); setD('hand_b_' + s, dh);
  // fingers: every finger bends in its own plane; closing the hand also brings the fingers together
  const F = arr(r.F), N = arr(r.N), A = arr(r.A), sp = p.s || 0;
  const H = (f, a, n) => F.clone().multiplyScalar(f).addScaledVector(A, a).addScaledVector(N, n).normalize();
  for (let k = 2; k <= 5; k++) {
    const js = r.fingers[k].map(arr), c = p.c[k - 1], q = k - 2, dir = js[2].clone().sub(js[0]); dir.addScaledVector(N, -dir.dot(N)).normalize();
    const now = Math.atan2(dir.dot(A), dir.dot(F)), want = ([.045, 0, -.045, -.10][q] + sp * [.13, .01, -.11, -.24][q]) * (1 - c) + [-.03, 0, .05, .10][q] * c - (q === 0 ? .13 * p.c[2] * (1 - c) : 0);
    const sgn = Math.sign(A.dot(N.clone().cross(F))) || 1, base = dh.clone().multiply(ax(N, (want - now) * sgn)), axis = dir.clone().cross(N).normalize();
    let sum = 0; for (let jn = 1; jn <= 3; jn++) { sum += c * [1.38, 1.62, .62][jn - 1]; setD(`f${k}${jn}_${s}`, base.clone().multiply(ax(axis, sum))); }
  }
  // thumb: each segment is aimed directly, from open through relaxed to closed over the fingers
  const js = r.fingers[1].map(arr), c = p.c[0], open = [H(.62, .72, .22), H(.80, .56, .18), H(.86, .48, .14)], relx = [H(.72, .50, .46), H(.90, .22, .36), H(.96, .06, .26)], fist = [H(.66, .12, .74), H(.42, -.72, .55), H(.12, -.98, .02)];
  for (let jn = 1; jn <= 3; jn++) {
    const d0 = js[jn].clone().sub(js[jn - 1]).normalize(), o = open[jn - 1].clone().lerp(relx[jn - 1], Math.max(0, 1 - sp)).normalize(), t = o.lerp(fist[jn - 1], Math.max(0, (c - .25) / .75)).normalize();
    setD(`f1${jn}_${s}`, dh.clone().multiply(Q().setFromUnitVectors(d0, t)));
  }
}
// ---- gesture library, for the left arm (x > 0); the right one is mirrored
const G = {
  rest:  { w: [1.95, -8.6, 1.0], f: [-.90, -.12, .35], n: [-.20, -.25, -.95], c: [.35, .22, .27, .33, .40] },
  low:   { w: [2.3, -8.1, 1.5], f: [-.55, .10, .80], n: [-.70, .35, -.45], c: [.25, .16, .22, .28, .35], s: .2 },
  tell:  { w: [2.45, -6.7, 1.9], f: [-.10, .62, .70], n: [-.72, .30, .45], c: [.12, .10, .17, .23, .30], s: .35 },
  tell2: { w: [2.0, -6.2, 2.0], f: [-.30, .72, .55], n: [-.62, .15, .62], c: [.12, .06, .13, .20, .27], s: .35 },
  open:  { w: [3.05, -5.7, 1.8], f: [.35, .80, .42], n: [-.30, .25, .90], c: [.06, .05, .09, .13, .18], s: .65 },
  up:    { w: [3.05, -4.2, 1.5], f: [.18, .98, .15], n: [-.22, -.05, 1], c: [.05, .03, .06, .09, .13], s: .75 },
  fist:  { w: [2.15, -5.3, 2.0], f: [-.05, .98, .15], n: [-.50, -.02, .86], c: [1, 1, 1, 1, 1] },
  fist2: { w: [2.3, -6.3, 2.2], f: [-.10, .92, .30], n: [-.58, -.10, .80], c: [1, 1, 1, 1, 1] },
  chop:  { w: [1.75, -5.9, 2.1], f: [-.10, .72, .68], n: [-.98, .0, .15], c: [.10, .04, .05, .07, .10] },
  point: { w: [2.75, -5.1, 1.9], f: [.16, .98, .10], n: [-.30, -.05, .95], c: [.92, .02, .97, 1, 1] },
  heart: { w: [2.15, -5.75, .70], f: [-.95, .30, -.05], n: [-.05, -.10, -1], c: [.12, .08, .10, .12, .16], pole: [1, -.9, .1], s: .1 },
  stop:  { w: [2.4, -5.1, 2.0], f: [.04, .99, .12], n: [-.10, -.1, 1], c: [.05, .02, .02, .03, .05], s: .35 },
};
// time, left pose, right pose, seconds of travel before the time
const K = [[0, 'rest', 'rest', .1], [.85, 'rest', 'low', .4], [2.3, 'tell', 'tell2', .6], [3.15, 'tell2', 'tell', .55],
  [4.1, 'tell', 'open', .55], [4.95, 'open', 'up', .55], [5.8, 'open', 'open', .5], [6.75, 'up', 'open', .55], [7.65, 'open', 'open', .5],
  [8.45, 'low', 'chop', .5], [9.35, 'fist2', 'chop', .45], [10.3, 'fist', 'fist', .4], [11.32, 'stop', 'stop', .25], [12.05, 'fist2', 'fist', .35], [12.55, 'fist', 'fist2', .3],
  [13.5, 'low', 'point', .65], [14.6, 'low', 'point', .4], [15.6, 'low', 'heart', .65], [16.6, 'fist2', 'heart', .5], [17.7, 'rest', 'heart', .6]];
const lerp = THREE.MathUtils.lerp, sm = (a, b, t) => { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10); };
const mix = (A, B, t) => ({ w: A.w.map((v, i) => lerp(v, B.w[i], t) + (i === 2 ? .5 * Math.sin(Math.PI * t) * Math.min(1, Math.hypot(A.w[0] - B.w[0], A.w[1] - B.w[1]) / 3) : 0)), f: A.f.map((v, i) => lerp(v, B.f[i], t)), n: A.n.map((v, i) => lerp(v, B.n[i], t)), c: A.c.map((v, i) => lerp(v, B.c[i], t)), s: lerp(A.s || 0, B.s || 0, t), pole: (A.pole || [.9, -1, -.55]).map((v, i) => lerp(v, (B.pole || [.9, -1, -.55])[i], t)) });
const warpT = t => { const w = sp.warp; if (!w) return t; const [A, B] = w; let i = 1; while (i < A.length - 1 && t > A[i]) i++; return lerp(B[i - 1], B[i], Math.min(1, Math.max(0, (t - A[i - 1]) / (A[i] - A[i - 1])))); };
function gesture(t, side, delay) {
  t = warpT(t - delay); let p = G[K[0][side]];
  for (let i = 1; i < K.length; i++) { const k = K[i]; if (t <= k[0] - k[3]) break; p = mix(p, G[k[side]], sm(k[0] - k[3], k[0] + .12, t)); }
  return p;
}
const n1 = (t, k) => Math.sin(t * 1.7 + k) * .5 + Math.sin(t * 2.9 + k * 2.3) * .3 + Math.sin(t * .8 + k * 4.1) * .4;
// ---- emotions
const L = Object.fromEntries(sp.lines.map(l => [l.emo, l]));
const win = (a, b, t, e = .35) => sm(a - e, a + e * .3, t) * (1 - sm(b - e * .3, b + e, t));
function emo(t) { return { joy: win(L.joy.start - .1, L.joy.end + .15, t), anger: win(L.anger.start - .1, L.anger.end + .25, t), serious: win(L.serious.start - .15, 99, t, .5) }; }
const envAt = t => { const i = t * 100, a = Math.floor(i); return Math.min(1.1, lerp(sp.env[a] || 0, sp.env[a + 1] || 0, i - a)); };
const VIS = { A: { open: .62, part: .2 }, O: { open: .42, pucker: .55 }, U: { open: .16, pucker: .85 }, E: { open: .36, wideMouth: .35, part: .2 }, I: { open: .16, wideMouth: .45, part: .3 }, M: { press: .35 }, F: { open: .05, part: .15 }, C: { open: .17, part: .2 } };
const all = sp.lines.flatMap(l => l.vis);
function mouth(t) {   // each sound is a soft bump, neighbours blend
  const o = {}; let tot = .35 * (1 - Math.min(1, envAt(t) * 2));
  for (const [a, b, v] of all) { if (b < t - .16 || a > t + .16) continue; const c = (a + b) / 2, h = (b - a) / 2 + .045, w = Math.exp(-(((t + .02 - c) / h) ** 2)) * (v === 'M' ? 1.8 : 1); tot += w; for (const k in VIS[v]) o[k] = (o[k] || 0) + VIS[v][k] * w; }
  const e = .55 + .55 * Math.min(1, envAt(t)); for (const k in o) o[k] = o[k] / Math.max(tot, .25) * e; return o;
}
const blinks = [.42, 1.9, 3.7, 5.5, 8.4, 9.2, 11.6, 14.3, 15.8, 17.0, 18.7, 20.5];
const blink = t => blinks.reduce((m, b) => { const x = t - b; return Math.max(m, x < 0 ? 1 - Math.min(1, -x / .07) : 1 - Math.min(1, Math.max(0, x - .035) / .12)); }, 0);
const setM = o => { for (const m of morphs) for (const [k, i] of Object.entries(m.morphTargetDictionary)) m.morphTargetInfluences[i] = o[k] || 0; };

const BG = { base: [246, 244, 239], joy: [226, 178, 84], anger: [122, 20, 32], serious: [168, 172, 178] };
cam.fov = 20;
function camera(t, e) {
  const wide = 12.6, joy = 13.3, ang = 10.6, ser = 11.2; let h = wide - sm(0, 4.5, t) * .8;
  h = lerp(h, joy, e.joy); h = lerp(h, ang - sm(L.anger.start, L.anger.end, t) * .9, e.anger); h = lerp(h, ser - sm(L.serious.start, sp.dur, t) * 1.6, e.serious);
  const top = 3.05, cy = top - h / 2, k = Math.tan(cam.fov * Math.PI / 360) * 2, d = h / k * U;
  const a = .05 * Math.sin(t * .35) + .10 * e.anger - .12 * e.serious - .04 * e.joy, sh = e.anger * envAt(t) * .02;
  const tx = V3(0, cy * U, 0); cam.position.set(Math.sin(a) * d + sh * U * Math.sin(t * 60), cy * U + .02 * e.joy, Math.cos(a) * d); cam.lookAt(tx);
}
function resize() { renderer.setPixelRatio(1); renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); renderer.getDrawingBufferSize(size); outline.uniforms.uW.value = 1.7 * innerWidth / 1080; }
uni.uWind.value = 1.6; uni.uInk.value = 1; renderer.toneMapping = THREE.NoToneMapping; resize();
sun.position.set(-1.0, 1.1, 1.7); sun.target.position.set(0, -.4, 0);
const pose0 = (over, cust) => { frame(0, over, cust); };
function frame(t, over, cust) {
  const e = emo(t), v = envAt(t), br = Math.sin(t * 1.9) * .5 + .5;
  uni.uTime.value = t * 1.3;
  const bgc = BG.base.map((c, i) => { let x = c; for (const k of ['joy', 'anger', 'serious']) x = lerp(x, BG[k][i], e[k]); return Math.round(x); });
  document.body.style.background = document.documentElement.style.background = `rgb(${bgc})`;
  // body
  setD('root', Q());
  const ch = Q().setFromEuler(new THREE.Euler(.012 * br + .05 * e.anger + .02 * v * e.anger - .02 * e.joy, .035 * n1(t * .6, 1) + .04 * e.serious, .018 * n1(t * .55, 3)));
  setD('chest', ch);
  const nod = .05 * v * (1 + .8 * e.anger), hx = .02 + .055 * n1(t, 5) * .7 + nod - .07 * e.joy + .06 * e.anger + .05 * e.serious, hy = .11 * n1(t * .8, 9) + (tw => tw > 11.2 && tw < 11.95 ? .17 * Math.sin((tw - 11.2) * 12.5) * win(11.32, 11.75, tw, .12) : 0)(warpT(t)), hz = .035 * n1(t * .7, 2) + .05 * e.joy * Math.sin(t * 2.4);
  const hd = Q().setFromEuler(new THREE.Euler(hx, hy, hz)); setD('neck', ch.clone().multiply(Q().slerp(hd, .45))); setD('head', ch.clone().multiply(hd));
  // eyes keep looking at the viewer
  const gz = Q().setFromEuler(new THREE.Euler(-hx * .75 + .02 * n1(t * .5, 7), -hy * .85 + .05 * Math.sign(Math.sin(t * .9)) * (1 - e.anger) * .6, 0)); for (const s of 'lr') setD('eye_' + s, D.head.clone().multiply(gz));
  // arms
  for (const s of 'lr') {
    const p = over ? structuredClone(G[over]) : mix(gesture(t, s === 'l' ? 1 : 2, s === 'l' ? .05 : 0), G.rest, 0), k = s === 'l' ? 0 : 11; p.w = p.w.map((x, i) => x + .10 * n1(t * 1.1, k + i * 3) + (i === 1 ? .22 * v * (.5 + e.anger + .5 * e.joy) * (over ? 0 : 1) : 0)); p.c = p.c.map((x, i) => Math.min(1, Math.max(0, x + .05 * n1(t * 1.3, k + i) * (x < .8)))); arm(s, p, ch);
  }
  // face
  const m = mouth(t), sml = e.joy * 1.25 + .15 * (1 - e.anger) * (1 - e.serious) + .22 * sm(L.serious.end + .1, L.serious.end + .9, t);
  const f = { ...m };
  f.open = (f.open || 0) * (1 + .35 * e.anger + .2 * e.joy - .15 * e.serious);
  f.smile = sml; f.pucker = (f.pucker || 0) * (1 - .5 * e.joy);
  f.snarl = .7 * e.anger * (.5 + .5 * v); f.sad = .95 * e.anger + .40 * e.serious * (1 - sm(L.serious.end, L.serious.end + .8, t)); f.wideMouth = (f.wideMouth || 0) + .25 * e.anger * v + .15 * e.joy;
  f.browDown = 1.7 * e.anger + .75 * e.serious; f.browUp = e.joy * (.7 + .5 * v) + (1 - e.joy - e.anger - e.serious) * (.12 + .3 * Math.max(0, n1(t * .9, 4)) * v); f.browInner = .15 * e.serious;
  f.squint = .42 * e.anger + .32 * e.joy + .25 * e.serious; f.wide = .25 * e.anger * v; f.blink = blink(t);
  if (f.blink > .1) { f.squint *= 1 - f.blink; f.wide *= 1 - f.blink; }
  setM(cust ? cust : f); camera(t, over || cust ? { joy: 0, anger: 0, serious: 0 } : e);
  if (cust) { cam.position.set(0, -.6 * U, 1.2); cam.lookAt(0, -.6 * U, 0); }
  if (window.__dbg) { cam.position.set(...window.__dbg.map(v => v * U)); const T = window.__at || [0, -5, 0]; cam.lookAt(T[0] * U, T[1] * U, T[2] * U); }
  renderer.render(scene, cam);
}
window.__frame = i => frame(i / 24); window.__test = pose0; window.__N = Math.round(sp.dur * 24); document.body.dataset.ready = 1; frame(0);

window.__hand = (c, s) => { G.t = { w: [2.3, -4.6, 2.2], f: [0, 1, 0], n: [0, 0, 1], c, s }; };
window.__pick = () => { const r = new THREE.Raycaster(), out = []; for (const y of [-.95, -1.02, -1.08, -1.14, -1.2]) { r.set(V3(0, y * U, 1.2), V3(0, 0, -1)); const h = r.intersectObjects(scene.children, true).filter(x => x.object.material !== outline)[0]; out.push(h && [y, h.object.name, h.object.material.name, h.uv && h.uv.toArray().map(v => +v.toFixed(3)), +(h.point.z / U).toFixed(2)]); } return out; };
