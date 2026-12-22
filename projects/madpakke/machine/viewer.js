import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
const D = window.DATA, raw = Uint8Array.from(atob(window.BLOB), c => c.charCodeAt(0)).buffer
const $ = q => document.querySelector(q), canvas = $('#c')
const R = new T.WebGLRenderer({canvas, antialias: true, preserveDrawingBuffer: true})
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.localClippingEnabled = true; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap
R.toneMapping = T.NeutralToneMapping
const S = new T.Scene(); S.background = new T.Color('#eceee8')
S.environment = new T.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .55
const W = new T.Group(); W.rotation.x = -Math.PI/2; S.add(W)          // model is z-up
const cam = new T.PerspectiveCamera(28, 1, 10, 6000), orb = new OrbitControls(cam, canvas)
orb.enableDamping = true; orb.maxPolarAngle = 1.75
const sun = new T.DirectionalLight('#fff', 2.1); sun.position.set(-250, 700, 420); sun.castShadow = true
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, {left: -480, right: 480, top: 480, bottom: -480, near: 50, far: 1800}); sun.shadow.bias = -.0006; sun.shadow.normalBias = .6
sun.target.position.set(137, 0, 0); S.add(sun, sun.target)
const floor = new T.Mesh(new T.PlaneGeometry(6000, 6000), new T.ShadowMaterial({opacity: .16})); floor.rotation.x = -Math.PI/2; floor.receiveShadow = true; S.add(floor)

const groups = {}, parts = []
const grp = g => groups[g] ||= (() => {const o = new T.Group(); o.matrixAutoUpdate = false; W.add(o); return o})()
const mat = (c, o = {}) => new T.MeshStandardMaterial({color: '#'+c, roughness: .55, side: T.DoubleSide, ...o})
const SHELL = ['Lower housing', 'Pantry frame', 'Lid'], CLEAR = ['Butter box', 'Cucumber box', 'Cheese box', 'Bread chimney']
for (const m of D.meshes) {
  let g = new T.BufferGeometry(), v = new Int16Array(raw, m.v[0], m.v[1]), p = new Float32Array(v.length)
  for (let i = 0; i < v.length; i++) p[i] = v[i]/50
  g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setIndex(new T.BufferAttribute(new Uint16Array(raw, m.f[0], m.f[1]), 1)); g = toCreasedNormals(g, .6)
  const steel = ['B9C2C4', 'DDE5E8', 'C9A24B'].includes(m.c), clear = CLEAR.includes(m.n)
  const a = new T.Mesh(g, mat(m.c, steel ? {metalness: .75, roughness: .35} : clear ? {transparent: true, opacity: .2, roughness: .15, depthWrite: false} : {}))
  a.castShadow = !clear; a.receiveShadow = !clear; a.renderOrder = clear ? 3 : 0; a.name = m.n
  const h = new T.Group(); h.add(a); grp(m.g).add(h); parts.push({m, a, h})
}
// chains
const link = new T.InstancedMesh(new T.BoxGeometry(7.6, 2.4, 3.4), mat('55605f', {metalness: .6}), 90)
const link2 = new T.InstancedMesh(link.geometry, link.material, 90); const chainG = new T.Group(); W.add(chainG); chainG.add(link, link2)
const loop = (s, a, b, r) => {          // counter-clockwise from (a,-r); returns x,y,angle
  const L = b-a, A = Math.PI*r, tot = 2*L+2*A; s = ((s%tot)+tot)%tot
  if (s < L) return [a+s, -r, 0]; s -= L
  if (s < A) return [b+r*Math.sin(s/r), -r*Math.cos(s/r), s/r]; s -= A
  if (s < L) return [b-s, r, 0]; s -= L
  return [a-r*Math.sin(s/r), r*Math.cos(s/r), s/r]
}
const M4 = new T.Matrix4(), Z = new T.Vector3(0, 0, 1)
function chain(mesh, a, b, s, z) {
  const tot = 2*(b-a)+2*Math.PI*D.R, n = Math.round(tot/9.525); mesh.count = n
  for (let i = 0; i < n; i++) {const [x, y, q] = loop(s+i*tot/n, a, b, D.R); M4.makeRotationAxis(Z, q).setPosition(x, y, z); mesh.setMatrixAt(i, M4)}
  mesh.instanceMatrix.needsUpdate = true; mesh.computeBoundingSphere()
}
// food
const FC = {butter: 'f4dc8c', cheese: 'f0b43c', cucumber: 'a9cf7c'}, food = new T.Group(); W.add(food)
const rm = (() => {const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#6b4128'; x.fillRect(0, 0, 256, 256)
  let r = 7; const f = () => (r = (r*16807)%2147483647)/2147483647
  for (let i = 0; i < 900; i++) {x.fillStyle = ['#4a2a18', '#8c5c38', '#a97a4c', '#5a3520'][i%4]; x.beginPath(); x.ellipse(f()*256, f()*256, 1+f()*4, 1+f()*2, f()*3, 0, 7); x.fill()}
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return new T.MeshStandardMaterial({map: t, roughness: .95})})()
const rye = () => {const o = new T.Mesh(new T.BoxGeometry(98, 95, 9.6), rm); o.castShadow = o.receiveShadow = true; food.add(o); return o}
function filling(n, t, plane) {
  const g = new T.Group(), k = () => mat(FC[n], {clippingPlanes: plane ? [plane] : [], roughness: .5})
  if (n === 'cucumber') for (const x of [-20.4, 20.4]) {
    const a = new T.Mesh(new T.CylinderGeometry(20, 20, t, 40), [mat('3f7a35', {clippingPlanes: plane ? [plane] : []}), k(), k()]); a.rotation.x = Math.PI/2; a.position.x = x; g.add(a)
  } else g.add(new T.Mesh(new T.BoxGeometry(80, 64, t), k()))
  g.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true}); food.add(g); return g
}
const ORDER = ['rye', 'butter', 'cucumber', 'cheese', 'cucumber', 'butter', 'rye'], THICK = D.food.at(-1).l.map(l => l[1])
// world z = -model y, so "keep model y > c" is normal (0,0,-1), constant -c
const pile = ORDER.map((n, i) => {const pl = new T.Plane(new T.Vector3(0, 0, -1), 0); const o = n === 'rye' ? rye() : filling(n, THICK[i], pl); return {n, t: THICK[i], o, pl}})
const stack = [...Array(10)].map(rye)
const blocks = D.fill.map(([n, t], i) => {const pl = new T.Plane(new T.Vector3(0, 0, 1), 0); return {n, t, x: D.xs[i+1], pl, main: filling(n, 88), slab: filling(n, t, pl)}})
// madpapir: a sheet that follows a path in x-z, its two margins pinched together at z = 77
const pm = mat('fbf6e6', {roughness: .8, transparent: true, opacity: .93})
const Y = [-72, -64, -48.6, -30, 0, 30, 48.6, 64, 72], edge = [1, 1, 0, 0, 0, 0, 0, 1, 1]
function sheet() {const g = new T.BufferGeometry(), n = 24; g.setAttribute('position', new T.BufferAttribute(new Float32Array(n*9*3), 3)); const o = new T.Mesh(g, pm); o.frustumCulled = false; o.castShadow = true; W.add(o); return o}
function lay(o, pts) {
  const a = o.geometry.attributes.position.array, ix = []; let k = 0
  for (const [x, z, c] of pts) for (let j = 0; j < 9; j++) {a[k++] = x; a[k++] = Y[j]; a[k++] = z+(76.8-z)*c*edge[j]}
  for (let i = 0; i+1 < pts.length; i++) for (let j = 0; j < 8; j++) {const p = i*9+j; ix.push(p, p+1, p+9, p+1, p+10, p+9)}
  o.geometry.setIndex(ix); o.geometry.attributes.position.needsUpdate = true; o.geometry.computeVertexNormals(); o.visible = pts.length > 1
}
const web = [sheet(), sheet(), sheet(), sheet()]
function paper(f, sealed) {
  const J = -62, up = [[-69, 167, 0], [J, 95, 0]], lo = [[-72, 33, 0], [-67, 52, 0], [J, 61.6, 0]], front = -49+f.push-1.2, rear = Math.min(49+f.push+1.2, J)
  const c = x => Math.min(1, Math.max(0, (J-x)/24)), top = 92.2, bot = 61.6
  if (front > J) {lay(web[0], [...up, [J, bot, 0]]); lay(web[1], lo); lay(web[2], []); lay(web[3], []); return}
  const run = (z, a, b) => [...Array(9)].map((_, i) => {const x = a+(b-a)*i/8; return [x, z, c(x)]})
  const jz = 95-(95-bot)*Math.min(1, sealed)
  const nose = z => [[front-1, z, c(front)], [front-3, 77, 1]]
  lay(web[2], [[J, sealed ? jz : 93, 0], ...run(top, sealed ? rear : J-1, front), ...nose(top)]); lay(web[3], [[J, bot, 0], ...run(bot, J-1, front), ...nose(bot)])
  lay(web[0], [...up, [J, sealed ? jz : 93, 0]]); lay(web[1], lo)
}
const EX = n => {                        // exploded offsets
  if (n === 'Lid') return [0, 0, 330]; if (/^(Crank|Folding)/.test(n)) return [150, 0, /shaft/.test(n) ? 90 : 160]
  if (/^(Butter|Cucumber|Cheese)/.test(n)) {const j = ['Butter', 'Cucumber', 'Cheese'].indexOf(n.split(' ')[0]); return [j*42+20, /box|follower/.test(n) ? 0 : /knife/.test(n) ? 90 : 0, /box|follower/.test(n) ? 260 : /knife/.test(n) ? 190 : 165]}
  if (/^Bread (ch|fo|ro|re)/.test(n)) return [-25, 0, /chimney|follower/.test(n) ? 260 : 175]
  if (n === 'Pantry frame') return [0, 420, 150]
  if (/^(Jaw|Crimp|Cut|Anvil|Edge|Wheel|Upper|Lower m|Lower roll)/.test(n)) return [-130, 0, /Upper/.test(n) ? 130 : /Lower|Anvil|low/.test(n) ? 20 : 75]
  if (/^(Tray (chassis)|Roller|Soft|Bread plate)/.test(n)) return [0, 0, n === 'Bread plate' ? 165 : 135]
  if (/^(Pusher|Tray rod|Chain pin|Contour|Bulk)/.test(n)) return [0, 0, /Contour/.test(n) ? 100 : 65]
  if (/^(Key|Comb|Shift|Yoke \d$)/.test(n)) return [0, -150, 20]
  if (n === 'Lower housing') return [0, 420, -20]; return [0, 0, 0]
}
for (const p of parts) p.ex = EX(p.m.n)
let u = 0, view = 'open', ex = 0, exT = 0, playing = false, hold = 0
const CAP = ['Bread stack drops the first slice', 'Butter, 0.8 mm', 'Cucumber, two rounds', 'Cheese, 3 mm', 'More cucumber on the way back', 'Butter again, for the lid', 'The same stack drops the lid', 'Pushed into the paper curtain', 'Jaw crimps and cuts. Lunch is packed']
const MV = {8: 'Tray returns home, ready for tomorrow'}
function at(k, i, f) {return k[i].map((a, j) => a+(k[Math.min(i+1, k.length-1)][j]-a)*f)}
function pose() {
  const q = u*D.N, i = Math.min(Math.floor(q), D.N*D.turns), f = q-i, F = D.food[i], F2 = D.food[Math.min(i+1, D.food.length-1)], mix = k => F[k]+(F2[k]-F[k])*f
  for (const g in D.tab) {
    const t = D.tab[g], [x, y, z, a] = at(t.k, i, g === 'latch' && Math.abs(t.k[i][2]-t.k[Math.min(i+1, t.k.length-1)][2]) > 1 ? 0 : f), m = grp(g).matrix
    if (t.axis) {m.makeRotationAxis(new T.Vector3(...t.axis), a*Math.PI/180); const c = new T.Vector3(...t.piv); m.setPosition(c.clone().sub(c.clone().applyMatrix4(m)))} else m.makeTranslation(x, y, z)
    grp(g).matrixWorldNeedsUpdate = true
  }
  for (const p of parts) p.h.position.set(...p.ex.map(v => v*ex))
  const s = mix('s'); chain(link, D.XL+D.DP, D.XR+D.DP, s-D.XL, 31.5); chain(link2, 60, D.XR+D.DP-108, u > 0 ? (Math.floor(u)+Math.min(1, (u%1)*2))*10*9.525 : 0, 9.2)
  const show = ex < .02; food.visible = true; chainG.visible = show; web.forEach(w => w.visible = show)
  const x = mix('push') < 0 ? mix('push') : mix('tray'); let z = mix('z')
  const ez = 165*ex; pile.forEach((p, j) => {
    const l = F.l[j]; p.o.visible = !!l; if (!l) return
    const fr = l[2]+(((F2.l[j] || l)[2])-l[2])*f; let zz = z+p.t/2+ez; if (p.n === 'rye') zz += (1-fr)*Math.max(0, D.F-z)
    p.o.position.set(x, 0, zz); p.pl.constant = -(32-64*fr)+.01; z += p.t
  })
  const turn = Math.min(Math.floor(u), 8), ph = Math.min(1, (u-turn)*2), done = u >= 9 ? 9 : turn, n0 = [0, 6].filter(k => done > k).length, now = (turn === 0 || turn === 6) && u < 9 && u > 0
  const drop = 10*(n0+(now && ph > .8 ? Math.min(1, (ph-.8)/.2) : 0)), used = n0+(now && ph > .13 ? 1 : 0)
  stack.forEach((o, j) => {o.visible = j >= used; o.position.set(-25*ex, 0, D.F+5+10*j-drop+260*ex)}); grp('foodbw').matrix.makeTranslation(0, 0, -drop); grp('foodbw').matrixWorldNeedsUpdate = true
  blocks.forEach((b, j) => {
    const ks = [[1, 5], [2, 4], [3]][j], cuts = ks.filter(k => done > k).length, live = ks.includes(turn) && u < 9, gy = F.gate[j]+(F2.gate[j]-F.gate[j])*f
    const low = live && ph > .5 ? Math.max(0, (ph-.85)/.15) : 0, d = b.t*(cuts+low), cut = live ? (ph < .5 ? Math.min(1, Math.max(0, (32-(36+gy))/64)) : 1) : 0
    const e = [ex*(j*42+20), 0, ex*260], h = 91.3-b.t-b.t*cuts
    b.main.position.set(b.x+e[0], 0, D.F+b.t+h/2-(live ? b.t*low : 0)+e[2]); b.main.children.forEach(c => b.n === 'cucumber' ? c.scale.y = h/88 : c.scale.z = h/88)
    b.slab.visible = cut < 1; b.slab.position.set(b.x+e[0], 0, D.F+b.t/2+e[2]); b.pl.constant = 32-64*cut
    if (live && ph > .5) {b.slab.visible = low > .99}
    grp(`food${j+1}w`).matrix.makeTranslation(0, 0, -d); grp(`food${j+1}w`).matrixWorldNeedsUpdate = true
  })
  if (show) {const sealed = u < 8 ? 0 : u < 8.25 ? -mix('jaw')/69.6 : 1; paper({push: mix('push')}, sealed); if (u > 8.3) {lay(web[0], [[-69, 167, 0], [-62, 95, 0], [-62, 61.6, 0]])}}
  $('#n').textContent = u >= 9 ? '18 / 18' : `${Math.min(18, Math.floor(u*2)+1)} / 18`; const mv = u%1 >= .5
  $('#t').textContent = u >= 9 ? 'One wrapped lunch. The machine is already back at its start' : view === 'explode' && !playing && u === 0 ? 'Lid, food boxes, wrapper, tray and one flat gear layer' : mv && MV[turn] || CAP[turn]
  $('#u').value = u
}
function look(v, snap) {
  view = v; exT = v === 'explode' ? 1 : 0
  document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v))
  for (const {m, a} of parts) {
    a.visible = true; const sh = SHELL.includes(m.n)
    if (sh) {const g = v === 'open'; a.visible = v !== 'mech' && !(v === 'open' && m.n === 'Lid'); a.material.transparent = g || m.n === 'Lid'; a.material.opacity = g ? .1 : m.n === 'Lid' ? .55 : 1; a.material.depthWrite = !g; a.castShadow = !g; a.renderOrder = 4; a.material.needsUpdate = true}
    if (/^(Shift rail|Comb ledge|Contour)/.test(m.n)) {const g = v === 'open'; a.material.transparent = g; a.material.opacity = g ? .16 : 1; a.material.depthWrite = !g; a.castShadow = !g; a.renderOrder = 2; a.material.needsUpdate = true}
    if (v === 'mech' && /box|chimney|follower|Upper roll/.test(m.n)) a.visible = false
  }
  blocks.forEach(b => b.main.traverse(o => o.visible = v !== 'mech')); stack.forEach(o => o.material.visible = true); stackG = v !== 'mech'
  goal = {closed: [[-330, 440, 830], [125, 92, 0]], open: [[-190, 270, 900], [100, 92, 0]], mech: [[-150, 640, 660], [130, 60, 0]], explode: [[-620, 760, 1330], [135, 235, -60]]}[v]; if (snap) fly = 1; else fly = 0
  from = [cam.position.toArray(), orb.target.toArray()]; if (snap) {ex = exT; place(1)}
}
let stackG = true, goal, from, fly = 1
function place(k) {const e = k*k*(3-2*k), asp = Math.max(1, 1.55/cam.aspect), tgt = new T.Vector3(...goal[1]), p = new T.Vector3(...goal[0]).sub(tgt).multiplyScalar(asp).add(tgt)
  cam.position.set(...from[0]).lerp(p, e); orb.target.set(...from[1]).lerp(tgt, e)}
function size() {const b = $('#stage').getBoundingClientRect(); R.setSize(b.width, b.height, false); cam.aspect = b.width/b.height; cam.updateProjectionMatrix()}
function draw() {pose(); if (!stackG) stack.forEach(o => o.visible = false); orb.update(); R.render(S, cam)}
addEventListener('resize', () => {size(); draw()}); size(); look('open', true)
document.querySelectorAll('nav button').forEach(b => b.onclick = () => look(b.dataset.v))
const set = p => {playing = p; $('#play').textContent = p ? 'Pause' : 'Crank'}
$('#play').onclick = () => {if (u >= 9) u = 0; set(!playing)}; $('#u').oninput = e => {set(false); u = +e.target.value}
let last = performance.now()
function tick(n) {const dt = Math.min(.05, (n-last)/1000); last = n
  if (playing) {u = Math.min(9, u+dt*.36); if (u >= 9) set(false)}
  if (fly < 1) {fly = Math.min(1, fly+dt/.8); place(fly)} ex += (exT-ex)*Math.min(1, dt*6); if (Math.abs(ex-exT) < .002) ex = exT
  draw(); requestAnimationFrame(tick)}
if (!location.hash.includes('film')) requestAnimationFrame(tick); else document.body.classList.add('film'), size()
window.shot = (v, uu, e, c) => {if (v !== view) look(v, true); u = uu; if (e != null) ex = exT = e; if (c) {cam.position.set(...c[0]); orb.target.set(...c[1])} orb.enableDamping = false; draw()}
window.ready = true
