'use strict';
{
const $ = id => document.getElementById(id);
const TALL = 2.5;            // hills and buildings are drawn this many times their height
const M = 1 / 100;           // one scene unit is 100 meters
const BUS = 174, POD = .55;  // dollars an hour for a bus with a driver; a pod's price against a van's
const PARTS = [['AM', 300, 540], ['MID', 540, 900], ['PM', 900, 1140], ['XEV', 1140, 1320]];
const PART_NAMES = {AM: 'in the morning rush', MID: 'at midday', PM: 'in the evening rush', XEV: 'after 7 p.m.'};
const SCENES = [
  ['today', "Today's buses", 'Standard buses with drivers'],
  ['plan', 'Van plan', 'Vans, but buses stay where they cost less'],
  ['vans', 'All vans', 'Trips as good as today'],
  ['more', 'Twice the service', 'Vans and pods, as good as buses twice as often'],
];
const VIEWS = {'Whole network': [0, 5, 540, 14], 'Downtown': [-122.3365, 47.6085, 42, 30], 'Ballard to U District': [-122.345, 47.665, 85, 5], 'Rainier Valley': [-122.29, 47.56, 90, -20], 'Bellevue': [-122.19, 47.615, 90, 10]};
const GROUPS = {1: 'Switch first', 2: 'Switch next', 3: 'Switch last'};
const state = {scene: 'plan', price: 80, now: 1020, speed: 1, playing: !matchMedia('(prefers-reduced-motion: reduce)').matches, route: '', walls: true, ride: false};
const partOf = t => (PARTS.find(p => t < p[2]) || PARTS[3])[0];
const money = v => '$' + (Math.round(v / 100) * 100).toLocaleString('en');
const clockText = t => { const h = Math.floor(t / 60), m = Math.floor(t % 60); return `${(h + 11) % 12 + 1}:${String(m).padStart(2, '0')} ${h < 12 ? 'a.m.' : 'p.m.'}`; };

async function load() {
  let got = 0;
  const one = async name => {
    const r = await fetch(name);
    if (!r.ok) throw new Error(name);
    const reader = r.body.getReader(), parts = [];
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      parts.push(value); got += value.length;
      $('wait').textContent = `Loading the map: ${(got / 1e6).toFixed(1)} MB`;
    }
    return JSON.parse(await new Blob(parts).text());
  };
  const [routes, plan, map, towers] = await Promise.all([one('routes.json'), one('plan.json'), one('map.json'), one('raw/buildings.json').catch(() => [])]);  // the map works without buildings
  return [routes, plan, map.concat(towers)];
}

function start([paths, plan, map]) {
  // ---- what runs when ----
  const info = {}, need = {}, trip = {};
  for (const x of plan) x.kind === 'route' ? info[x.r] = x : x.kind === 'part' ? need[x.r + '|' + x.p] = x : trip[x.p] = x;
  const names = Object.keys(info).sort((a, b) => (/^\d/.test(a) ? 1 : 0) - (/^\d/.test(b) ? 1 : 0) || a.localeCompare(b, 'en', {numeric: true}));
  const groups = new Map();  // route, direction and part of the day: its trips in order
  paths.forEach((p, i) => {
    for (let k = 0; k < p.trips.length; k += 2) {
      const at = p.trips[k], key = `${p.r}|${partOf(Math.max(300, at))}|${p.d}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push([at, p.trips[k + 1], i]);
    }
  });
  for (const g of groups.values()) g.sort((a, b) => a[0] - b[0]);
  const spread = (g, ratio, kind, out, shift = .5) => {  // the same service hours, with ratio times as many trips
    const n = Math.max(1, Math.round(g.length * ratio));
    for (let j = 0; j < n; j++) {
      const u = Math.min(g.length - 1, Math.max(0, (j + shift) / n * g.length - .5)), i = Math.floor(u), next = g[Math.min(i + 1, g.length - 1)], own = g[Math.round(u)];
      out.push({at: g[i][0] + (u - i) * (next[0] - g[i][0]), took: own[1], path: own[2], kind});
    }
  };
  const serves = (scene, price, route, part) => {
    const n = need[route + '|' + part];
    return scene === 'today' || !n || (scene === 'plan' && n.price < price) ? 'bus' : 'van';
  };
  const fleet = (scene, price) => {
    const out = [];
    for (const [key, g] of groups) {
      const [r, part, d] = key.split('|'), n = need[r + '|' + part];
      if (serves(scene, price, r, part) === 'bus' || !n.van[d]) for (const t of g) out.push({at: t[0], took: t[1], path: t[2], kind: 'bus'});
      else if (scene === 'more') { spread(g, n.more[d][0], 'van', out); if (n.more[d][1]) spread(g, n.more[d][1], 'pod', out, .25); }
      else spread(g, n.van[d], 'van', out);
    }
    return out;
  };
  const today = fleet('today', 0);
  let running = [];

  // ---- the scene ----
  const size = map[0], ground = map.filter(x => x.kind === 'row').map(x => x.h), rows = ground.length, cols = ground[0].length;
  const cx = size.east / 2, cy = size.north / 2;
  const X = e => (e - cx) * M, Z = n => (cy - n) * M;
  const height = (e, n) => {
    const c = Math.min(cols - 1.001, Math.max(0, e / size.east * cols - .5)), r = Math.min(rows - 1.001, Math.max(0, (1 - n / size.north) * rows - .5));
    const i = Math.floor(r), j = Math.floor(c), a = r - i, b = c - j;
    return (ground[i][j] * (1 - a) * (1 - b) + ground[i][j + 1] * (1 - a) * b + ground[i + 1][j] * a * (1 - b) + ground[i + 1][j + 1] * a * b) * M * TALL;
  };
  const canvas = $('view');
  const renderer = new THREE.WebGLRenderer({canvas, antialias: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 1, .5, 3000);
  const orbit = new THREE.OrbitControls(camera, canvas);
  Object.assign(orbit, {enableDamping: true, dampingFactor: .08, maxPolarAngle: 1.45, minDistance: 4, maxDistance: 1100, screenSpacePanning: false});
  const sky = new THREE.HemisphereLight(0xffffff, 0xb9c4bd, .62), sun = new THREE.DirectionalLight(0xffffff, .62);
  sun.position.set(-300, 330, -200);
  scene.add(sky, sun);

  const paper = document.createElement('canvas');
  paper.width = 2048; paper.height = Math.round(2048 * size.north / size.east);
  const skin = new THREE.CanvasTexture(paper);
  skin.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const land = new THREE.BufferGeometry(), pos = [], uv = [], idx = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    pos.push(X((c + .5) / cols * size.east), ground[r][c] * M * TALL, Z((1 - (r + .5) / rows) * size.north));
    uv.push((c + .5) / cols, 1 - (r + .5) / rows);
    if (r && c) { const a = r * cols + c; idx.push(a - cols - 1, a - 1, a, a - cols - 1, a, a - cols); }
  }
  // the sides of the slab
  const rim = [];
  for (let c = 0; c < cols; c++) rim.push(c);
  for (let r = 1; r < rows; r++) rim.push(r * cols + cols - 1);
  for (let c = cols - 2; c >= 0; c--) rim.push((rows - 1) * cols + c);
  for (let r = rows - 2; r >= 0; r--) rim.push(r * cols);
  land.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  land.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  land.setIndex(idx);
  land.computeVertexNormals();
  scene.add(new THREE.Mesh(land, new THREE.MeshLambertMaterial({map: skin})));
  const side = [];
  for (let k = 1; k < rim.length; k++) {
    const a = rim[k - 1] * 3, b = rim[k] * 3, A = [pos[a], pos[a + 1], pos[a + 2]], B = [pos[b], pos[b + 1], pos[b + 2]], A0 = [A[0], -7, A[2]], B0 = [B[0], -7, B[2]];
    side.push(...A, ...A0, ...B, ...B, ...A0, ...B0);
  }
  const edge = new THREE.BufferGeometry();
  edge.setAttribute('position', new THREE.Float32BufferAttribute(side, 3));
  edge.computeVertexNormals();
  const edgeSkin = new THREE.MeshLambertMaterial({side: THREE.DoubleSide});
  scene.add(new THREE.Mesh(edge, edgeSkin));

  // buildings
  const tower = [];
  for (const b of map) if (b.kind === 'tower') {
    const p = [];
    for (let i = 0; i < b.p.length; i += 2) p.push(new THREE.Vector2(b.p[i], b.p[i + 1]));
    if (THREE.ShapeUtils.isClockWise(p)) p.reverse();
    const low = height(p[0].x, p[0].y), top = low + b.h * M * TALL;
    p.forEach((a, i) => { const c = p[(i + 1) % p.length], x1 = X(a.x), z1 = Z(a.y), x2 = X(c.x), z2 = Z(c.y), g = low - .3; tower.push(x1, g, z1, x2, g, z2, x2, top, z2, x1, g, z1, x2, top, z2, x1, top, z1); });
    for (const f of THREE.ShapeUtils.triangulateShape(p, [])) for (const i of f) tower.push(X(p[i].x), top, Z(p[i].y));
  }
  const city = new THREE.BufferGeometry();
  city.setAttribute('position', new THREE.Float32BufferAttribute(tower, 3));
  city.computeVertexNormals();
  const citySkin = new THREE.MeshLambertMaterial({side: THREE.DoubleSide});
  scene.add(new THREE.Mesh(city, citySkin));

  // routes: points every 120 meters or less, on the ground
  const routes = paths.map(p => {
    const pts = [[p.line[0], p.line[1]]];
    let x = p.line[0], y = p.line[1];
    for (let i = 2; i < p.line.length; i += 2) {
      const dx = p.line[i], dy = p.line[i + 1], n = Math.ceil(Math.hypot(dx, dy) / 120) || 1;
      for (let k = 1; k <= n; k++) pts.push([x + dx * k / n, y + dy * k / n]);
      x += dx; y += dy;
    }
    const far = [0], P3 = pts.map(q => [X(q[0]), height(q[0], q[1]), Z(q[1])]);
    for (let i = 1; i < pts.length; i++) far.push(far[i - 1] + Math.hypot(P3[i][0] - P3[i - 1][0], P3[i][2] - P3[i - 1][2]));
    const inside = pts.map(q => q[0] > 0 && q[1] > 0 && q[0] < size.east && q[1] < size.north);
    return {P: P3, far, long: far[far.length - 1], inside, stops: p.stops, r: p.r, wall: p.wall};
  });
  const zoomed = {road: {value: .55}, wall: {value: .05}};  // road half-widths and wall heights shrink as you move in
  const stretch = (material, uniform) => { material.onBeforeCompile = sh => { sh.uniforms.size = uniform; sh.vertexShader = 'attribute vec3 push;\nuniform float size;\n' + sh.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position + push * size;'); }; return material; };
  const strip = list => {
    const v = [], push = [], ranges = [];
    for (const {P, inside} of list) {
      const from = v.length / 3;
      for (let i = 1; i < P.length; i++) if (inside[i] && inside[i - 1]) {
        const a = P[i - 1], b = P[i], d = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, nx = -(b[2] - a[2]) / d / 2, nz = (b[0] - a[0]) / d / 2;
        for (const [p, s] of [[a, 1], [b, 1], [a, -1], [a, -1], [b, 1], [b, -1]]) { v.push(p[0], p[1] + .03, p[2]); push.push(nx * s, .12, nz * s); }
      }
      ranges.push([from, v.length / 3]);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    g.setAttribute('push', new THREE.Float32BufferAttribute(push, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(v.length), 3));
    return {g, ranges};
  };
  const roads = strip(routes);
  const roadMesh = new THREE.Mesh(roads.g, stretch(new THREE.MeshBasicMaterial({vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8}), zoomed.road));
  roadMesh.frustumCulled = false;
  scene.add(roadMesh);
  const wallSkin = stretch(new THREE.MeshBasicMaterial({vertexColors: true, transparent: true, opacity: .3, side: THREE.DoubleSide, depthWrite: false}), zoomed.wall);
  const walls = new THREE.Mesh(new THREE.BufferGeometry(), wallSkin);
  walls.frustumCulled = false;
  scene.add(walls);

  // vehicles: a body, a band of windows and a roof
  const vehicle = (long, wide, tall) => {
    const box = (w, h, l, y, shade) => { const g = new THREE.BoxGeometry(w, h, l).toNonIndexed(); g.translate(0, y, 0); const n = g.attributes.position.count; g.setAttribute('color', new THREE.Float32BufferAttribute(Array(n * 3).fill(shade), 3)); return g; };
    const parts = [box(wide, tall * .5, long, tall * .3, 1), box(wide * .96, tall * .28, long * .97, tall * .66, .22), box(wide, tall * .16, long, tall * .88, 1)], out = new THREE.BufferGeometry();
    for (const name of ['position', 'normal', 'color']) out.setAttribute(name, new THREE.Float32BufferAttribute(parts.flatMap(g => [...g.attributes[name].array]), 3));
    return out;
  };
  const kinds = {bus: [vehicle(1, .26, .3), 1600], van: [vehicle(.58, .24, .3), 4200], pod: [vehicle(.36, .22, .24), 1600]};
  for (const k in kinds) {
    const [g, most] = kinds[k], mesh = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({vertexColors: true, emissiveIntensity: .35}), most);
    mesh.frustumCulled = false; mesh.count = 0;
    scene.add(mesh);
    kinds[k] = mesh;
  }

  // ---- colors, for both themes ----
  const colors = {};
  const theme = () => {
    const probe = document.createElement('i'); document.body.append(probe);
    const read = name => { probe.style.color = `var(--${name})`; const [r, g, b] = getComputedStyle(probe).color.match(/[\d.]+/g).map(Number); return new THREE.Color(r / 255, g / 255, b / 255); };
    for (const n of ['bg', 'ink', 'bus', 'van', 'pod', 'soft']) colors[n] = read(n);
    probe.remove();
    const dark = colors.bg.r < .5;
    scene.background = new THREE.Color(dark ? '#0a161d' : '#e4ebe6');
    edgeSkin.color.set(dark ? '#223a45' : '#d8d6c4');
    citySkin.color.set(dark ? '#6c8791' : '#f3efe0');
    sky.intensity = dark ? .75 : .62; sun.intensity = dark ? .5 : .62;
    const g = paper.getContext('2d'), sx = paper.width / size.east, sy = paper.height / size.north;
    g.fillStyle = dark ? '#36505a' : '#f7f5e6'; g.fillRect(0, 0, paper.width, paper.height);
    g.fillStyle = dark ? '#11303f' : '#a9d8e8';
    for (const w of map) if (w.kind === 'water') {
      g.beginPath();
      for (const r of w.rings) { for (let i = 0; i < r.length; i += 2) g[i ? 'lineTo' : 'moveTo'](r[i] * sx, paper.height - r[i + 1] * sy); g.closePath(); }
      g.fill('evenodd');
    }
    skin.needsUpdate = true;
    for (const k in kinds) { kinds[k].material.color.copy(colors[k]); kinds[k].material.emissive.copy(colors[k]); }
    paint();
  };

  let painted = '';
  const paint = () => {  // color each route by what serves it now, and rebuild the walls
    const part = partOf(state.now), c = roads.g.attributes.color;
    routes.forEach((r, i) => {
      const col = colors[serves(state.scene, state.price, r.r, part)].clone(), dim = state.route && state.route !== r.r;
      col.lerp(scene.background, dim ? .85 : .5);
      for (let k = roads.ranges[i][0]; k < roads.ranges[i][1]; k++) c.setXYZ(k, col.r, col.g, col.b);
    });
    c.needsUpdate = true;
    const v = [], vc = [], up = [];
    if (state.walls) for (const r of routes) {
      const w = r.wall && r.wall[part];
      if (!w || (state.route && state.route !== r.r)) continue;
      const col = colors[serves(state.scene, state.price, r.r, part)];
      let k = 0;
      for (let i = 1; i < r.P.length; i++) {
        if (!r.inside[i] || !r.inside[i - 1]) continue;
        const f = 1000 * r.far[i - 1] / r.long;
        while (k + 2 < w.length && w[k + 2] <= f) k += 2;
        const h = w[k + 1], a = r.P[i - 1], b = r.P[i];
        if (h <= 0) continue;
        v.push(...a, ...b, ...b, ...a, ...b, ...a);
        up.push(0, 0, 0, 0, 0, 0, 0, h, 0, 0, 0, 0, 0, h, 0, 0, h, 0);
        for (let q = 0; q < 6; q++) vc.push(col.r, col.g, col.b);
      }
    }
    walls.geometry.dispose();
    walls.geometry = new THREE.BufferGeometry();
    walls.geometry.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    walls.geometry.setAttribute('push', new THREE.Float32BufferAttribute(up, 3));
    walls.geometry.setAttribute('color', new THREE.Float32BufferAttribute(vc, 3));
    wallSkin.opacity = state.route ? .42 : .22;
    painted = part;
  };

  // ---- moving ----
  const place = (r, share, out) => {  // where a vehicle is, given the share of its trip time gone by
    const s = r.stops, t = share * 1000;
    let i = 2;
    while (i < s.length - 2 && s[i + 1] < t) i += 2;
    const f = s[i - 2] + (s[i] - s[i - 2]) * Math.min(1, Math.max(0, (t - s[i - 1]) / (s[i + 1] - s[i - 1] || 1))), d = f / 1000 * r.long;
    let a = 0, b = r.far.length - 1;
    while (b - a > 1) { const m = (a + b) >> 1; r.far[m] <= d ? a = m : b = m; }
    if (!r.inside[a] || !r.inside[b]) return false;
    const p = r.P[a], q = r.P[b], u = (d - r.far[a]) / (r.far[b] - r.far[a] || 1);
    out.x = p[0] + (q[0] - p[0]) * u; out.y = p[1] + (q[1] - p[1]) * u; out.z = p[2] + (q[2] - p[2]) * u;
    out.turn = Math.atan2(q[0] - p[0], q[2] - p[2]); out.tilt = -Math.atan2(q[1] - p[1], Math.hypot(q[0] - p[0], q[2] - p[2]) || 1);
    return true;
  };
  const at = {x: 0, y: 0, z: 0}, mat = new THREE.Matrix4(), spin = new THREE.Quaternion(), turn = new THREE.Euler(0, 0, 0, 'YXZ'), where = new THREE.Vector3(), big = new THREE.Vector3();
  let seen = [], riding = null;
  const move = () => {
    const zoom = camera.position.distanceTo(orbit.target), grow = Math.max(.24, Math.min(6, zoom * .0165)), count = {bus: 0, van: 0, pod: 0}, on = {bus: 0, van: 0, pod: 0};
    seen = [];
    zoomed.road.value = Math.max(.14, Math.min(.75, zoom * .0016)); zoomed.wall.value = Math.min(.045, .0015 + zoom * .0001); walls.visible = !state.ride;
    const lift = .05 + zoomed.road.value * .12;
    for (const v of running) {
      const share = (state.now - v.at) / v.took;
      if (share < 0 || share >= 1) continue;
      on[v.kind]++;
      const r = routes[v.path];
      if ((state.route && state.route !== r.r) || !place(r, share, at) || count[v.kind] >= kinds[v.kind].instanceMatrix.count) continue;
      const off = Math.min(grow * .3, .9);  // keep to the right
      where.set(at.x - Math.cos(at.turn) * off, at.y + lift, at.z + Math.sin(at.turn) * off);
      turn.set(at.tilt, at.turn, 0);
      kinds[v.kind].setMatrixAt(count[v.kind]++, mat.compose(where, spin.setFromEuler(turn), big.setScalar(grow)));
      seen.push(v, where.x, where.y, where.z);
      if (v === riding) { v.here = [where.x, where.y, where.z, at.turn]; }
    }
    for (const k in kinds) { kinds[k].count = count[k]; kinds[k].instanceMatrix.needsUpdate = true; }
    return on;
  };

  // ---- the panel ----
  const price = () => state.price, per = {bus: () => BUS, van: price, pod: () => price() * POD};
  const cost = on => Object.keys(on).reduce((s, k) => s + on[k] * per[k](), 0);
  const count = list => { const n = {bus: 0, van: 0, pod: 0}; for (const v of list) if (state.now >= v.at && state.now < v.at + v.took) n[v.kind]++; return n; };
  const label = SCENES.reduce((o, s) => (o[s[0]] = s[1], o), {});
  const readout = on => {
    $('nBus').textContent = on.bus.toLocaleString('en'); $('nVan').textContent = on.van.toLocaleString('en'); $('nPod').textContent = on.pod.toLocaleString('en');
    const part = partOf(state.now), t = trip[part], was = cost(count(today)), is = cost(on), mins = state.scene === 'plan' ? t.plan[(state.price - 30) / 5] : t[state.scene];
    const short = state.scene === 'today' ? null : {plan: 'Plan', vans: 'Vans', more: 'Twice'}[state.scene];
    const pair = (title, a, b, show) => { const top = Math.max(a, b) || 1, bar = (n, v, c) => `<div class="bar ${c}"><span>${n}</span><i style="width:${100 * v / top}%"></i><span>${show(v)}</span></div>`; return `<div><span class="lab" style="margin:0">${title}</span>${bar('Today', a, short ? '' : 'plan')}${short ? bar(short, b, 'plan') : ''}</div>`; };
    $('bars').innerHTML = pair('Cost on the street, an hour', was, is, v => money(v)) + pair(`Average trip ${PART_NAMES[part]}`, t.today, mins, v => v.toFixed(1) + ' min');
    $('clock').textContent = clockText(state.now);
    if (document.activeElement !== $('time') || state.playing) $('time').value = state.now;
    if (part !== painted) { paint(); about(); }
  };
  const about = () => {
    const r = info[state.route], n = need[state.route + '|' + partOf(state.now)];
    $('ride').hidden = !r; $('ride').textContent = state.ride ? 'Stop riding' : 'Ride along';
    $('info').textContent = r ? `${GROUPS[r.group]}. Over the whole day, standard buses cost less once vans top $${r.price} an hour. ${n ? `Right now that point is $${n.price}, so the plan runs ${n.price < state.price ? 'buses' : 'vans'}. ` : ''}It takes about ${r.per} vans to replace a bus.${r.highway ? ' Uses a highway or fast road.' : ''}` : 'Or click a vehicle on the map.';
  };
  const sync = () => {
    $('what').textContent = SCENES.find(x => x[0] === state.scene)[2] + '.';
    $('priceOut').textContent = '$' + state.price;
    const kept = Object.values(need).filter(n => n.p === partOf(state.now) && n.price < state.price).length, all = Object.values(need).filter(n => n.p === partOf(state.now)).length;
    $('priceNote').textContent = state.scene === 'plan' ? `${kept} of ${all} routes keep standard buses ${PART_NAMES[partOf(state.now)]}.` : state.scene === 'today' ? 'Pick another choice above to see vans.' : 'Changes the cost only. Pick the van plan to see routes flip.';
    $('play').textContent = state.playing ? 'Pause' : 'Play';
  };
  const change = () => { running = fleet(state.scene, state.price); paint(); sync(); about(); readout(move()); };
  $('scenes').insertAdjacentHTML('beforeend', SCENES.map(([id, a, b]) => `<label class="pick"><input type="radio" name="scene" id="s-${id}" value="${id}"${id === state.scene ? ' checked' : ''}><b>${a}</b></label>`).join(''));
  $('route').insertAdjacentHTML('beforeend', names.map(n => `<option value="${n}">${/^\d/.test(n) ? 'Route ' + n : n}</option>`).join(''));
  $('views').innerHTML = Object.keys(VIEWS).map(v => `<button type="button">${v}</button>`).join('');

  // ---- the camera ----
  let fly = null;
  const goTo = (target, eye, ms = 1400) => { fly = {t0: performance.now(), ms: matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : ms, a: orbit.target.clone(), b: target, c: camera.position.clone(), d: eye}; };
  const lonlat = (lon, lat) => { const e = (lon + 122.46) / .52 * size.east, n = (lat - 47.27) / .53 * size.north; return new THREE.Vector3(X(e), height(e, n), Z(n)); };
  const look = (target, far, deg, low = .62) => { const a = deg * Math.PI / 180; return target.clone().add(new THREE.Vector3(Math.sin(a) * Math.cos(low) * far, Math.sin(low) * far, Math.cos(a) * Math.cos(low) * far)); };
  const view = (name, ms) => { state.ride = false; riding = null; about(); const [a, b, far, deg] = VIEWS[name], wide = name === 'Whole network', t = wide ? new THREE.Vector3(a, 0, b) : lonlat(a, b), tall = camera.aspect < 1 ? 1.25 : 1; goTo(t, look(t, far * tall, deg, wide ? .85 : .55), ms); };
  const frame = route => {
    const box = new THREE.Box3();
    for (const r of routes) if (r.r === route) r.P.forEach((p, i) => r.inside[i] && box.expandByPoint(where.set(...p)));
    const t = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
    goTo(t, look(t, Math.max(30, Math.max(s.x, s.z) * 1.7 * (camera.aspect < 1 ? 1.4 : 1)), 12, .75));
  };
  const chooseRoute = (r, move = true) => { state.route = r; state.ride = false; riding = null; $('route').value = r; paint(); about(); if (move) r ? frame(r) : view('Whole network'); };

  // ---- controls ----
  $('scenes').addEventListener('change', e => { state.scene = e.target.value; change(); });
  $('price').addEventListener('input', e => { state.price = +e.target.value; change(); });
  $('time').addEventListener('input', e => { state.now = +e.target.value; readout(move()); sync(); about(); });
  $('speed').addEventListener('change', e => { state.speed = +e.target.value; });
  $('play').addEventListener('click', () => { state.playing = !state.playing; sync(); });
  $('walls').addEventListener('change', e => { state.walls = e.target.checked; paint(); });
  $('route').addEventListener('change', e => chooseRoute(e.target.value));
  $('views').addEventListener('click', e => { if (e.target.tagName === 'BUTTON') view(e.target.textContent); });
  $('live').addEventListener('click', () => {
    const [h, m, s] = new Intl.DateTimeFormat('en-GB', {timeZone: 'America/Los_Angeles', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'}).format(new Date()).split(':').map(Number), t = h * 60 + m + s / 60;
    if (t < 300 || t >= 1320) { $('live').textContent = 'Runs 5 a.m. to 10 p.m.'; setTimeout(() => { $('live').textContent = 'Seattle now'; }, 2500); return; }
    state.now = t; state.speed = 1 / 60; state.playing = true; $('speed').value = '0.0166667'; sync(); about(); readout(move());
  });
  $('ride').addEventListener('click', () => { state.ride = !state.ride; riding = null; fly = null;
    if (state.ride) { state.speed = 1 / 6; state.playing = true; $('speed').value = '0.1666667'; sync(); } else frame(state.route);
    about();
  });
  let down = null;
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; fly = null; });
  const nearest = e => {
    const box = canvas.getBoundingClientRect(), mx = e.clientX - box.left, my = e.clientY - box.top;
    let best = null, near = 22;
    for (let i = 0; i < seen.length; i += 4) {
      where.set(seen[i + 1], seen[i + 2], seen[i + 3]).project(camera);
      if (where.z > 1) continue;
      const d = Math.hypot((where.x + 1) / 2 * box.width - mx, (1 - where.y) / 2 * box.height - my);
      if (d < near) { near = d; best = seen[i]; }
    }
    return best && {v: best, mx, my};
  };
  canvas.addEventListener('pointermove', e => {
    const hit = e.pointerType === 'mouse' && !e.buttons && nearest(e), tag = $('tag');
    tag.style.display = hit ? 'block' : 'none';
    if (hit) { const n = routes[hit.v.path].r; tag.textContent = `${/^\d/.test(n) ? 'Route ' + n : n}, ${{bus: 'standard bus', van: 'van', pod: 'pod'}[hit.v.kind]}`; tag.style.transform = `translate(${Math.min(hit.mx + 14, canvas.clientWidth - 170)}px,${hit.my + 14}px)`; }
  });
  canvas.addEventListener('pointerleave', () => { $('tag').style.display = 'none'; });
  canvas.addEventListener('click', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) { const hit = nearest(e); if (hit) chooseRoute(routes[hit.v.path].r, false); } });

  const fit = () => { const w = canvas.parentElement.clientWidth, h = canvas.parentElement.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
  const watch = new ResizeObserver(fit);
  watch.observe(canvas.parentElement);
  new MutationObserver(theme).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme);

  // put back what the viewer had chosen when a new version loads
  const kept = self.claude?.hot;
  kept?.snapshot?.(() => ({...state, eye: camera.position.toArray(), target: orbit.target.toArray()}));
  const boot = d => {
    fit();
    if (d && d.scene) {
      Object.assign(state, d, {ride: false});
      for (const k of ['price', 'route']) $(k).value = state[k];
      $('s-' + state.scene).checked = true; $('walls').checked = state.walls;
      $('speed').value = [...$('speed').options].reduce((a, o) => Math.abs(o.value - state.speed) < Math.abs(a - state.speed) ? o.value : a, '1');
    }
    running = fleet(state.scene, state.price);
    theme(); sync(); about();
    const [a, b, far, deg] = VIEWS['Whole network'], t = new THREE.Vector3(a, 0, b);
    orbit.target.copy(t); camera.position.copy(look(t, far * (camera.aspect < 1 ? 1.25 : 1), deg, .85));
    if (d && d.eye) { camera.position.fromArray(d.eye); orbit.target.fromArray(d.target); } 
    $('wait').hidden = true;
    let last = performance.now(), told = 0;
    const tick = ms => {
      const gone = Math.min(.1, (ms - last) / 1000); last = ms;
      if (state.playing) { state.now += gone * state.speed; if (state.now >= 1320) state.now = 300; }
      if (fly) {
        const u = Math.min(1, (ms - fly.t0) / fly.ms), s = u * u * (3 - 2 * u);
        orbit.target.lerpVectors(fly.a, fly.b, s); camera.position.lerpVectors(fly.c, fly.d, s);
        if (u === 1) fly = null;
      }
      const on = move();
      if (state.ride) {
        if (!riding || state.now < riding.at || state.now >= riding.at + riding.took) { riding = running.filter(v => routes[v.path].r === state.route && state.now >= v.at && state.now < v.at + v.took * .6).sort((p, q) => q.at - p.at)[0] || null; }
        else if (riding.here) {
          const [x, y, z, dir] = riding.here, t = where.set(x, y + .5, z), eye = big.set(x - Math.sin(dir) * 7, y + 4, z - Math.cos(dir) * 7), k = 1 - Math.pow(.02, gone);
          if (orbit.target.distanceTo(t) > 25) { orbit.target.copy(t); camera.position.copy(eye); }
          orbit.target.lerp(t, Math.min(1, k * 2)); camera.position.lerp(eye, k);
        }
      }
      const floor = height((camera.position.x / M) + cx, cy - camera.position.z / M) + .6;
      orbit.update();
      if (camera.position.y < floor) camera.position.y = floor;
      renderer.render(scene, camera);
      if (ms - told > 250) { told = ms; readout(on); sync(); }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  kept?.ready ? kept.ready(boot) : boot(kept?.data ?? {});
}

if (!self.THREE) $('wait').textContent = "The 3D library didn't load. Check your connection and reload the page.";
else load().then(start).catch(e => { console.error(e); $('wait').hidden = false; $('wait').textContent = /webgl/i.test(e.message) ? "This browser can't show 3D graphics. Try a recent version of Chrome, Edge, Firefox or Safari." : "The map didn't load. Reload the page to try again."; });
}
