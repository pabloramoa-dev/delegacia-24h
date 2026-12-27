// MOTOR 3D DVH — formas, materiais, personagens, luz e câmera. Não editar por episódio.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export { THREE };
export const W = window.LARG || 1080, H = window.ALT || 1920;
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(W, H); document.body.appendChild(R.domElement);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping;
export const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, W / H, .1, 200);
S.fog = new THREE.Fog(0x101830, 14, 60);
let seed = 7; export const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, ss = x => { x = cl(x); return x * x * (3 - 2 * x) }, eo = x => 1 - Math.pow(1 - cl(x), 3);
export const zz = (t, f = 0) => Math.sin(t * 61 + f) * .6 + Math.sin(t * 97 + f * 2) * .4; // tremor
export const elenco = [], cenas = {};
/* materiais e formas */
const mc = {}; export const M = (c, r = .65, o = {}) => { const k = c + '|' + r + JSON.stringify(o); return mc[k] ||= new THREE.MeshStandardMaterial({ color: c, roughness: r, ...o }) };
export const mesh = (g, m, p, par, sh = 1) => { const o = new THREE.Mesh(g, m); if (p) o.position.set(...p); o.castShadow = o.receiveShadow = !!sh; par && par.add(o); return o };
export const box = (w, h, d, m, p, par, r = .03) => mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), m, p, par);
export const sph = (r, m, p, par, sc) => { const o = mesh(new THREE.SphereGeometry(r, 28, 20), m, p, par); sc && o.scale.set(...sc); return o };
export const cyl = (r1, r2, h, m, p, par, n = 24) => mesh(new THREE.CylinderGeometry(r1, r2, h, n), m, p, par);
export const G = (par, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); (par || S).add(g); return g };
export const tex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); f(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.g = g; return t };
export const glow = (c, i = 1.5) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: c, emissiveIntensity: i });
const brick = tex(512, 512, (g, w, h) => { g.fillStyle = '#b9a08c'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++)for (let x = -1; x < 5; x++) { g.fillStyle = `hsl(${14 + rnd() * 8},${48 + rnd() * 12}%,${42 + rnd() * 12}%)`; const X = x * 128 + (y % 2) * 64; g.fillRect(X + 4, y * 64 + 4, 120, 56); g.fillStyle = 'rgba(60,20,10,.25)'; for (let k = 0; k < 3; k++)g.fillRect(X + 12, y * 64 + 14 + k * 15, 104, 4) } });
brick.wrapS = brick.wrapT = THREE.RepeatWrapping;
export const brickM = (a, b) => { const t = brick.clone(); t.repeat.set(a, b); t.needsUpdate = true; return new THREE.MeshStandardMaterial({ map: t, roughness: .9 }) };

const sky = new THREE.ShaderMaterial({ side: 2, depthWrite: false, fog: false, uniforms: { a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, st: { value: 1 } }, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;uniform vec3 a,b;uniform float st;void main(){float k=smoothstep(-.02,.55,p.y);vec3 c=mix(b,a,k);vec3 q=p*90.;vec3 i=floor(q);float h=fract(sin(dot(i,vec3(12.98,78.23,37.7)))*43758.5);float d=length(fract(q)-.5);c+=st*step(.985,h)*smoothstep(.22,.0,d)*vec3(1.,.95,.85);gl_FragColor=vec4(c,1.);}' });
mesh(new THREE.SphereGeometry(110, 32, 24), sky, null, S, 0);

export const hemi = new THREE.HemisphereLight(0xffffff, 0x404040, 1), dir = new THREE.DirectionalLight(0xffffff, 2), pA = new THREE.PointLight(0xffffff, 0, 16, 1.6), pB = new THREE.PointLight(0xffffff, 0, 16, 1.6);
dir.castShadow = true; dir.shadow.mapSize.set(2048, 2048); dir.shadow.bias = -.0006; dir.shadow.normalBias = .03; S.add(hemi, dir, dir.target, pA, pB);
/* luz({ceu:[topo,base,estrelas], hemi:[ceu,chao,int], dir:[cor,int,[de],[para],tam], a:[cor,int,x,y,z], b:[...], exp, nevoa}) */
export function luz(o = {}) {
  const c = o.ceu || [0x070b1c, 0x16284a, 0]; sky.uniforms.a.value.set(c[0]); sky.uniforms.b.value.set(c[1]); sky.uniforms.st.value = c[2] || 0; S.fog.color.set(o.nevoa || c[1]);
  const h = o.hemi || [0x6f8cc8, 0x2a2030, .7]; hemi.color.set(h[0]); hemi.groundColor.set(h[1]); hemi.intensity = h[2];
  const d = o.dir || [0xffe6c8, 1.8, [2, 4, 5], [0, 1, -1], 3.5]; dir.color.set(d[0]); dir.intensity = d[1]; const p = d[3] || [0, 1, -1]; dir.target.position.set(...p); dir.position.set(p[0] + d[2][0], p[1] + d[2][1], p[2] + d[2][2]); const k = dir.shadow.camera, s = d[4] || 3.5; k.left = k.bottom = -s; k.right = k.top = s; k.near = .1; k.far = 40; k.updateProjectionMatrix(); dir.shadow.radius = 5;
  for (const [L, v] of [[pA, o.a], [pB, o.b]]) { L.intensity = v ? v[1] : 0; if (v) { L.color.set(v[0]); L.position.set(v[2], v[3], v[4]) } }
  R.toneMappingExposure = o.exp || 1.15
}
/* câmera: camera([x,y,z, olhaX,olhaY,olhaZ, fov], [idem], k) */
export function camera(a, b = a, k = 0) { const p = a.map((v, i) => mix(v, b[i] ?? v, k)); cam.up.set(0, 1, 0); cam.position.set(p[0], p[1], p[2]); cam.lookAt(p[3], p[4], p[5]); cam.fov = p[6] || 38 }
export const treme = (t, a) => { cam.position.x += zz(t, 1) * a; cam.position.y += zz(t, 8) * a };
/* personagens: hs = short|social|long|bun|curly|rabo|calvo|capuz|capacete|cap|none */
const L1 = .29, L2 = .29, Q1 = .41, Q2 = .41;
function ik(a, t, h, l1, l2) { const d = t.clone().sub(a); let D = d.length(); const mx = l1 + l2 - .002; if (D > mx) { d.multiplyScalar(mx / D); D = mx } const u = d.clone().normalize(), p = h.clone().sub(u.clone().multiplyScalar(h.dot(u))).normalize(); const x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), y = Math.sqrt(Math.max(0, l1 * l1 - x * x)); return [a.clone().addScaledVector(u, x).addScaledVector(p, y), a.clone().add(d)] }
const UP = V(0, 1, 0); const link = (m, a, b) => { m.position.copy(a).add(b).multiplyScalar(.5); m.quaternion.setFromUnitVectors(UP, b.clone().sub(a).normalize()) };
export function Pessoa(o) {
  const c = { o }, g = c.g = G(o.par || S); elenco.push(c); const sk = c.sk = new THREE.MeshStandardMaterial({ color: o.skin, roughness: .55 }); c.sk0 = new THREE.Color(o.skin); const sh = M(o.shirt, .8), pa = M(o.pants, .85), hr = M(o.hair, .75);
  const u = c.u = G(g, 0, .8, 0), fat = o.fat || 1;
  const body = mesh(new THREE.CapsuleGeometry(.235, .27, 8, 24), sh, [0, .24, 0], u); body.scale.set(1.06 * fat, 1, .84 * fat); sph(.22, pa, [0, .0, 0], u, [1.08 * fat, .72, .9 * fat]); cyl(.09, .1, .14, sk, [0, .54, 0], u);
  const cap = (r, l, m, p) => mesh(new THREE.CapsuleGeometry(r, l, 6, 16), m, null, p);
  c.arm = [1, -1].map(s => ({ s, a: cap(.085, L1, o.tank ? sk : sh, u), b: cap(.07, L2, sk, u), h: sph(.095, sk, null, u) }));
  c.leg = [1, -1].map(s => ({ s, a: cap(.105, Q1 - .02, pa, g), b: cap(.085, Q2 - .04, o.short ? sk : pa, g), f: box(.19, .13, .34, M(o.shoe || 0x2a2a35, .6), null, g, .06) }));
  const h = c.h = G(u, 0, .86, .01); sph(.34, sk, [0, 0, 0], h, [1, 1.04, .96]); for (const s of [1, -1]) sph(.075, sk, [s * .335, -.02, 0], h, [.6, 1, .9]); sph(.05, sk, [0, -.05, .335], h, [1, .9, 1]);
  c.eye = [1, -1].map(s => { const e = G(h, s * .125, .045, .262); sph(.088, M(0xffffff, .25), null, e, [1, 1.12, .62]); const p = G(e); sph(.05, M(o.iris || 0x2a1810, .2), [0, 0, .04], p, [1, 1.08, .5]); sph(.014, glow(0xffffff, 1), [.016, .02, .067], p); const l = mesh(new THREE.SphereGeometry(.096, 24, 12, 0, 6.3, 0, Math.PI / 2), sk, null, e); l.scale.set(1.02, 1.12, .7); const br = mesh(new THREE.CapsuleGeometry(.021, .1, 4, 10), hr, null, h); return { s, e, p, l, br } });
  c.mo = sph(.1, M(0x4a1016, .6), [0, -.165, .285], h, [1, .5, .4]); c.tg = sph(.06, M(0xd8525c, .6), [0, -.2, .3], h, [1, .4, .4]); c.te = box(.11, .025, .03, M(0xffffff, .4), [0, -.13, .318], h, .01);
  c.arc = mesh(new THREE.TorusGeometry(.075, .014, 8, 20, Math.PI * .8), M(0x5a1a1c, .7), [0, -.17, .315], h, 0);
  const hs = o.hs; if (hs != 'none') { const q = mesh(new THREE.SphereGeometry(.365, 32, 20, 0, 6.3, 0, hs == 'cap' ? 1.45 : 1.5), hs == 'cap' ? M(o.cap, .7) : hr, [0, .03, -.03], h); q.visible = !['calvo', 'capuz', 'capacete'].includes(hs); q.rotation.x = hs == 'cap' ? -.12 : -.42 }
  if (hs == 'cap') { const b = box(.42, .035, .3, M(o.cap, .7), [0, .13, .4], h, .02); b.rotation.x = .12 }
  if (hs == 'bun') { sph(.16, hr, [0, .38, -.14], h); for (const s of [1, -1])sph(.13, hr, [s * .27, .12, .04], h) }
  if (hs == 'curly') for (let i = 0; i < 42; i++) { const a = rnd() * 6.28, b = rnd() * 1.25, r = .34; const z = Math.sin(b) * Math.sin(a) * r; if (z > .2) continue; sph(.085 + rnd() * .04, hr, [Math.sin(b) * Math.cos(a) * r, Math.cos(b) * r + .05, z - .03], h) }
  if (hs == 'long') { sph(.3, hr, [0, -.12, -.18], h, [1.15, 1.35, .7]); for (const s of [1, -1])sph(.12, hr, [s * .33, -.12, -.02], h, [.65, 2.1, 1]) }
  if (hs == 'short') { sph(.12, hr, [.12, .3, .17], h, [1.3, .7, .9]); sph(.12, hr, [-.08, .32, .16], h, [1.4, .7, .9]) }
  if (hs == 'capuz') { const q = mesh(new THREE.SphereGeometry(.41, 32, 24, 0, 6.3, 0, 2.05), new THREE.MeshStandardMaterial({ color: o.cap || 0x23262f, roughness: .95, side: 2 }), [0, .02, -.07], h); q.rotation.x = -.95; sph(.2, M(o.cap || 0x23262f, .95), [0, .5, -.1], u, [1.5, .6, 1.1]) }
  if (hs == 'capacete') { const q = mesh(new THREE.SphereGeometry(.4, 32, 20, 0, 6.3, 0, 1.45), M(o.cap || 0xffc21a, .35), [0, .06, 0], h); const b = cyl(.43, .43, .03, M(o.cap || 0xffc21a, .35), [0, .1, .04], h, 40); box(.08, .05, .7, M(o.cap || 0xffc21a, .35), [0, .45, 0], h, .02) }
  if (hs == 'calvo') { for (const s of [1, -1]) { sph(.13, hr, [s * .3, .02, -.08], h, [.55, 1.1, 1.4]); } sph(.3, hr, [0, -.02, -.13], h, [1.12, .7, .85]) }
  if (hs == 'rabo') { sph(.13, hr, [0, .24, -.36], h); const q = sph(.12, hr, [0, .0, -.46], h, [.9, 2.1, .8]); q.rotation.x = .25; sph(.12, hr, [.13, .27, .19], h, [1.5, .6, .8]) }
  if (hs == 'social') { sph(.12, hr, [.1, .31, .12], h, [1.7, .55, 1.2]); sph(.11, hr, [-.14, .28, .12], h, [1.2, .55, 1.2]) }
  if (o.bigode) for (const s of [1, -1]) { const b = sph(.07, hr, [s * .055, -.108, .325], h, [1.25, .5, .5]); b.rotation.z = -s * .25 }
  if (o.gravata) { box(.07, .3, .03, M(o.gravata, .6), [0, .27, .215], u, .01); box(.09, .07, .05, M(o.gravata, .6), [0, .44, .185], u, .02) }
  if (o.paleto) { const m = M(o.paleto, .8); for (const s of [1, -1]) { const b = mesh(new THREE.CapsuleGeometry(.105, .3, 6, 16), m, [s * .15 * fat, .22, .075], u); b.scale.z = 1.35; b.rotation.z = s * .1 } }
  if (o.distintivo) { const b = cyl(.055, .055, .02, M(0xffc83a, .25, { metalness: .8 }), [.12, .33, .235], u, 6); b.rotation.x = Math.PI / 2 }
  if (o.beard) { const b = mesh(new THREE.SphereGeometry(.35, 28, 16, 0, 6.3, 1.98, 1.17), hr, [0, .0, -.005], h); b.scale.set(1.005, 1.05, .975) }
  if (o.glasses) for (const s of [1, -1])mesh(new THREE.TorusGeometry(.105, .014, 8, 28), M(0x3a2a55, .3), [s * .125, .04, .34], h);
  if (o.shades) { box(.2, .13, .05, M(0x08080c, .08), [.125, .05, .335], h, .04); box(.2, .13, .05, M(0x08080c, .08), [-.125, .05, .335], h, .04); box(.6, .03, .03, M(0x08080c, .2), [0, .09, .315], h, .01) }
  if (o.chain) { const k = mesh(new THREE.TorusGeometry(.17, .022, 8, 30), M(0xffc83a, .2, { metalness: .8 }), [0, .42, .09], u); k.rotation.x = 1.15 }
  if (o.phones) { const b = mesh(new THREE.TorusGeometry(.38, .03, 10, 30, Math.PI), M(0x2f6fe0, .4), [0, .02, 0], h); for (const s of [1, -1]) { const e = cyl(.13, .13, .1, M(0x2f6fe0, .4), [s * .37, -.02, 0], h); e.rotation.z = Math.PI / 2 } }
  g.scale.setScalar(o.sc || .9);
  c.set = p => {
    const hy = p.hip ?? .8; u.position.set(p.hx || 0, hy, p.hz || 0); u.rotation.set(p.lean || 0, p.tw || 0, p.roll || 0); h.rotation.set(...(p.head || [0, 0, 0]));
    c.arm.forEach((A, i) => { const a = V(A.s * .25 * fat, .43, 0), t = V(...(i ? p.R : p.L) || [A.s * .33, -.1, .08]); const hint = V(...(i ? p.hR : p.hL) || [A.s * .8, -.4, -.5]); const [e, w] = ik(a, t, hint, L1, L2); link(A.a, a, e); link(A.b, e, w); A.h.position.copy(w) });
    c.leg.forEach((A, i) => { const a = V(A.s * .12 + (p.hx || 0), hy - .02, p.hz || 0), t = V(...(i ? p.fR : p.fL) || [A.s * .14, .1, 0]); const [k, w] = ik(a, t, V(A.s * .15, .1, 1), Q1, Q2); link(A.a, a, k); link(A.b, k, w); A.f.position.set(w.x, w.y - .03, w.z + .06); A.a.visible = A.b.visible = A.f.visible = !p.noleg });
    const br = p.brow || 0, bl = p.bl || 0; c.eye.forEach(E => { E.l.rotation.x = -1 + (p.lid ?? .12) * 2.5; E.e.scale.setScalar(p.wide || 1); E.p.position.set((p.gx || 0) * .035, (p.gy || 0) * .035, (1 - (p.pup || 1)) * .05); E.p.scale.setScalar(p.pup || 1); E.br.position.set(E.s * .13, .175 + bl, .3); E.br.rotation.set(0, 0, Math.PI / 2 - E.s * br) });
    const op = p.mo || 0; c.mo.visible = c.te.visible = op > .03; c.tg.visible = op > .25; c.mo.scale.set((p.mw || 1), .15 + op * 1.0, .42); c.mo.position.y = -.175 - op * .02; c.tg.position.y = -.2 - op * .05; c.te.position.y = -.175 + op * .07; c.te.scale.x = (p.mw || 1);
    const s = p.sm ?? -.6; c.arc.visible = op <= .03; c.arc.scale.set(p.mw || 1, Math.abs(s) + .05, 1); c.arc.rotation.z = s > 0 ? Math.PI * 1.1 : Math.PI * .1; c.arc.position.y = s > 0 ? -.15 : -.2;
    c.sk.color.copy(c.sk0).lerp(new THREE.Color(0xd8241c), p.red || 0);
  }; c.at = (x, y, z, r = 0) => { g.position.set(x, y, z); g.rotation.y = r }; c.set({}); return c
}


export const cena = (n, f) => { const g = G(S); g.visible = false; const api = f(g) || {}; api.g = g; cenas[n] = api; return api };
export const objetos = []; export const solto = o => { objetos.push(o); o.visible = false; return o };
/* mostra(cena, ...personagens/objetos): o resto do mundo some */
export function mostra(c, ...q) { for (const k in cenas) cenas[k].g.visible = false; elenco.forEach(p => p.g.visible = false); objetos.forEach(p => p.visible = false); if (c) c.g.visible = true; q.forEach(p => (p.g || p).visible = true) }
/* poses prontas */
export const pose = {
  parado: (x = {}) => ({ hip: .79, L: [.36, -.06, .06], R: [-.36, -.06, .06], fL: [.15, .1, 0], fR: [-.15, .1, .03], ...x }),
  sentado: (x = {}) => ({ hip: .58, fL: [.18, .1, .5], fR: [-.18, .1, .48], L: [.28, .12, .38], R: [-.28, .12, .38], ...x }),
  celular: (x = {}) => ({ hip: .58, fL: [.18, .1, .5], fR: [-.18, .1, .48], L: [.12, .34, .44], R: [-.08, .3, .46], hL: [.9, -.8, 0], hR: [-.9, -.8, 0], head: [.28, 0, 0], ...x }),
  rendido: (x = {}) => ({ hip: .79, L: [.46, .86, .12], R: [-.46, .86, .12], hL: [1, -.3, 0], hR: [-1, -.3, 0], fL: [.15, .1, 0], fR: [-.15, .1, 0], ...x }),
};
export const cara = {
  feliz: { mo: .45, mw: 1.45, brow: .12, bl: .05, lid: .1 }, sorriso: { sm: 1.1, mw: 1.4, brow: .08, bl: .03, lid: .2 }, triste: { sm: -1, mw: 1.1, brow: .5, lid: .4, gy: -.5 }, choque: { mo: .8, mw: .8, brow: .3, bl: .08, lid: 0, wide: 1.12, pup: .65 }, raiva: { sm: -.8, mw: 1.2, brow: -.55, bl: -.02, lid: .25 }, malicia: { sm: 1.2, mw: 1.7, brow: -.4, bl: .0, lid: .32 }, serio: { sm: -.15, mw: 1, brow: -.15, lid: .22 }, medo: { mo: .3, mw: 1.3, brow: .55, bl: .05, lid: 0, pup: .6, wide: 1.1 },
};
/* roda(TL, planos): liga o motor. planos[id](u, D, k, t) */
export const boca = (TL, id, t) => { const l = TL.voz.find(v => v.n == id); if (!l || !l.env) return 0; const i = (t - l.a) * 30; return i < 0 ? 0 : (l.env[i | 0] || 0) };
export function roda(TL, planos) {
  window.shot = (t, q = .92) => {
    t = Math.min(t, TL.end - .001); const s = TL.shots.find(x => t < x.b) || TL.shots.at(-1); if (!planos[s.n]) return 'preto'; const u = t - s.a, D = s.b - s.a;
    planos[s.n](u, D, u / D, t); cam.updateProjectionMatrix(); R.render(S, cam); return R.domElement.toDataURL('image/jpeg', q)
  };
  window.capa = (q = .95) => { planos.capa(); cam.updateProjectionMatrix(); R.render(S, cam); return R.domElement.toDataURL('image/jpeg', q) };
  Promise.all(['900 40px Montserrat', '700 40px Montserrat', '600 40px Montserrat', '400 40px Anton'].map(f => document.fonts.load(f))).then(() => window.ready = 1)
}
