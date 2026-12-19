/* 《相对论 · 你的导航》V2 · 深空胶片 DEEP SPACE
 * 无旁白，读底部一行字幕；屏上把每句话演出来。
 * 事实：慢7μs/天（狭义）、快45μs/天（广义）、净+38μs/天、38μs×c≈11km/天、1μs≈300m、调慢4.57mHz。
 * 出处：Ashby 2003 (DOI:10.12942/lrr-2003-1)、ESA Navipedia、北斗官网、NIST TN 1385。示意：非按比例。 */
(function () {
'use strict';
const { clamp, lerp, seg, smooth, ss, E, fade, hash, rng, rgba, mix } = VK;
const K = VKit, P = K.PAL.night;

const GOLD = '#FFC857', ICE = '#59E0FF', ROSE = '#FF3D6E', INK = '#F3F6FC', DIM = '#8C97B5', EMBER = '#FF7A45';

/* ============ 时间表 ============ */
const T = {
  open: 0.4, ein: 4.5, einOut: 9.2, title: 9.8, titleEnd: 13.0,
  sig: 13.6, nano: 20.4,
  sr: 27.2, srOut: 33.5, srName: 36.0, srNameOut: 43.5,
  gr: 43.5, grOut: 53.0, grName: 53.5, grNameOut: 61.5,
  net: 61.5, netOut: 69.5,
  boom: 70.0, boomOut: 81.5,
  tune: 82.0, tuneOut: 92.0,
  sync: 92.5, syncOut: 101.0,
  hist: 101.5, hist2: 112.5, histOut: 121.0,
  close: 121.5, closeOut: 128.5,
  final: 129.0, credits: 133.0, end: 139,
};

const SUBS = [
  { a: 0.4,  b: 4.2,  zh: '你的手机定位，靠的是天上的卫星。', en: 'Your phone knows where you are, thanks to satellites.' },
  { a: 4.5,  b: 9.3,  zh: '其实，是爱因斯坦一百年前，写下的一条公式。', en: 'Actually — a formula Einstein wrote a century ago.' },
  { a: 13.6, b: 20.0, zh: '卫星不停报时，手机一算，就知道离它多远。', en: 'The satellite broadcasts time; your phone computes the distance.' },
  { a: 20.4, b: 26.5, zh: '所以时钟要准到纳秒——一微秒，就是{三百米}。', en: 'The clock must be exact to the nanosecond — one microsecond is 300 metres.' },
  { a: 27.2, b: 33.5, zh: '可卫星飞得太快，它的钟，每天慢 {7 微秒}。', en: 'But the satellite flies too fast — its clock runs 7 microseconds slow.' },
  { a: 36.0, b: 43.0, zh: '运动得越快，时间越慢。', en: 'The faster you move, the slower time runs.' },
  { a: 43.5, b: 53.0, zh: '可它又飞得太高，离地球引力太远，钟每天快 {45 微秒}。', en: 'Yet it flies too high, where gravity is weak — 45 microseconds fast.' },
  { a: 53.5, b: 61.0, zh: '引力越弱，时间越快。', en: 'The weaker the gravity, the faster time runs.' },
  { a: 61.5, b: 69.5, zh: '一慢一快，引力赢了——每天，净快 {38 微秒}。', en: 'Gravity wins — a net 38 microseconds fast a day.' },
  { a: 70.0, b: 81.5, zh: '38 微秒，听着小——乘以光速，每天漂 {!11 公里}。', en: '38 microseconds, times the speed of light — 11 kilometres off.' },
  { a: 82.0, b: 92.0, zh: '工程师把卫星钟，出厂前调慢 {4.57 毫赫兹}。', en: 'Engineers tune the clock 4.57 millihertz slow before launch.' },
  { a: 92.5, b: 101.0, zh: '让它上天以后，正好和地面的钟对上。', en: 'In orbit, it ticks exactly with the ground.' },
  { a: 101.5, b: 112.0, zh: '1983 年，一架客机误入领空被击落，GPS 才向民用开放。', en: 'In 1983, a jet was shot down — GPS opened to civilians.' },
  { a: 112.5, b: 121.0, zh: '2000 年，军方关掉干扰，精度从{一百米}，跳到{五米}。', en: 'In 2000, the scramble stopped — 100 metres down to 5.' },
  { a: 121.5, b: 128.5, zh: '今天，你的每一次导航，都是爱因斯坦在指路。', en: 'Today, every step you navigate is Einstein guiding you.' },
  { a: 129.0, b: 132.8, zh: '差之毫厘，谬以千里。', en: 'A miss by a hair, a miss by a thousand miles.' },
];

const MARKS = [
  { t: 0.4, no: '00', zh: '序', en: 'PROLOGUE' },
  { t: 13.6, no: '01', zh: '距', en: 'RANGE' },
  { t: 27.2, no: '02', zh: '慢', en: 'SLOW' },
  { t: 43.5, no: '03', zh: '快', en: 'FAST' },
  { t: 61.5, no: '04', zh: '净', en: 'NET' },
  { t: 70.0, no: '05', zh: '差', en: 'GAP' },
  { t: 82.0, no: '06', zh: '调', en: 'TUNE' },
  { t: 101.5, no: '07', zh: '史', en: 'HISTORY' },
  { t: 129.0, no: '08', zh: '归', en: 'RETURN' },
];

/* ============ 镜头运动：每镜缓推 + 切镜轻弹 ============ */
const SHOTS = [[0, 4.5], [4.5, 9.8], [9.8, 13.6], [13.6, 20.4], [20.4, 27.2], [27.2, 36], [36, 43.5], [43.5, 53.5], [53.5, 61.5], [61.5, 70], [70, 82], [82, 92.5], [92.5, 101.5], [101.5, 121.5], [121.5, 129], [129, 133], [133, 139]];
function camAt(t) {
  let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i][1]) i++;
  const a = SHOTS[i][0], b = SHOTS[i][1], u = clamp((t - a) / (b - a));
  let z = 1 + 0.05 * u;                                  // 每镜 5% 缓推
  const k = t - a;
  if (k >= 0 && k < .6) z += .045 * Math.exp(-k / .13);  // 切镜瞬间轻弹，避免硬切感
  return z;
}

/* ============ 震屏 ============ */
function jitter(t, t0, amt, dur) {
  const k = (t - t0) / (dur || .35);
  if (k < 0 || k > 1) return [0, 0];
  const f = (1 - k) * (1 - k);
  return [Math.sin((t - t0) * 163) * amt * f, Math.cos((t - t0) * 137) * amt * f];
}

/* ============ Plate A（Blender 3D 轨道全景 120 帧 · 4.0s · 无缝循环） ============ */
const PLATE = (() => { const a = []; for (let i = 1; i <= 120; i++) { const im = new Image(); im.src = 'renders/plates/plateA_' + String(i).padStart(4, '0') + '.png'; a.push(im); } return a; })();
function plateAt(lt) {
  const fi = Math.min(119, Math.max(0, Math.floor(lt * 30)));
  const im = PLATE[fi];
  return (im && im.complete && im.naturalWidth > 0) ? im : null;
}

/* ============ 地球 ============ */
const LAND = (() => {
  const r = rng(19), out = [];
  for (let i = 0; i < 6; i++) {
    const ang = r() * 6.2832, dist = .12 + r() * .64, sz = .1 + r() * .13;
    const pts = [];
    for (let k = 0; k < 10; k++) { const a = k / 10 * 6.2832, rr = sz * (.6 + .52 * r()); pts.push([Math.cos(a) * rr, Math.sin(a) * rr * .72]); }
    out.push({ ang, dist, pts });
  }
  return out;
})();

const ETEX = new Image(); ETEX.src = 'assets/earth_disc.jpg';
const MIMG = (() => { const mk = s => { const im = new Image(); im.src = s; return im; };
  return { ein: mk('assets/einstein_head.jpg'), sat: mk('assets/gps_satellite_navstar2f.jpg'), clock: mk('assets/atomic_clock_nist_f2.jpg') }; })();

function cover(x, im, dx, dy, dw, dh) {
  const ar = im.naturalWidth / im.naturalHeight, dr = dw / dh;
  let sw, sh, sx, sy;
  if (ar > dr) { sh = im.naturalHeight; sw = sh * dr; sx = (im.naturalWidth - sw) / 2; sy = 0; }
  else { sw = im.naturalWidth; sh = sw / dr; sx = 0; sy = (im.naturalHeight - sh) / 2; }
  x.drawImage(im, sx, sy, sw, sh, dx, dy, dw, dh);
}
function photoCircle(fr, im, cx, cy, r, a) {
  if (a <= .01 || !(im.complete && im.naturalWidth)) return false;
  const x = fr.x;
  x.save(); x.globalAlpha *= clamp(a);
  x.beginPath(); x.arc(cx, cy, r, 0, 6.2832); x.clip();
  cover(x, im, cx - r, cy - r, r * 2, r * 2);
  x.restore();
  return true;
}
function photoCard(fr, im, cx, cy, w, h, r, a) {
  if (a <= .01 || !(im.complete && im.naturalWidth)) return false;
  const x = fr.x;
  x.save(); x.globalAlpha *= clamp(a);
  x.beginPath(); x.roundRect(cx - w / 2, cy - h / 2, w, h, r || 10); x.clip();
  cover(x, im, cx - w / 2, cy - h / 2, w, h);
  x.restore();
  fr.rect(cx - w / 2, cy - h / 2, w, h, { color: '#9FB6D6', w: 1.4, a: .5 * a, r: r || 10 });
  return true;
}

function earth(x, cx, cy, R, t) {
  if (ETEX.complete && ETEX.naturalWidth > 0) {
    x.save(); x.beginPath(); x.arc(cx, cy, R, 0, 6.2832); x.clip();
    x.drawImage(ETEX, 2, 92, 2864, 2864, cx - R, cy - R, R * 2, R * 2);
    const vg = x.createRadialGradient(cx - R * .32, cy - R * .32, R * .15, cx, cy, R);
    vg.addColorStop(0, 'rgba(210,235,255,0.10)'); vg.addColorStop(.55, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(1,6,16,0.60)');
    x.fillStyle = vg; x.fillRect(cx - R, cy - R, R * 2, R * 2);
    x.restore();
    const a2 = x.createRadialGradient(cx, cy, R * .9, cx, cy, R * 1.2);
    a2.addColorStop(0, 'rgba(110,200,255,0.28)'); a2.addColorStop(.45, 'rgba(90,170,255,0.10)'); a2.addColorStop(1, 'rgba(90,170,255,0)');
    x.fillStyle = a2; x.beginPath(); x.arc(cx, cy, R * 1.2, 0, 6.2832); x.fill();
    x.strokeStyle = 'rgba(170,230,255,0.55)'; x.lineWidth = 2.4;
    x.beginPath(); x.arc(cx, cy, R * .995, 0, 6.2832); x.stroke();
    return;
  }
  const g = x.createRadialGradient(cx - R * .36, cy - R * .4, R * .05, cx, cy, R);
  g.addColorStop(0, '#4F95DD'); g.addColorStop(.38, '#2560A6'); g.addColorStop(.74, '#0D2C50'); g.addColorStop(1, '#04101D');
  x.fillStyle = g; x.beginPath(); x.arc(cx, cy, R, 0, 6.2832); x.fill();
  x.save(); x.beginPath(); x.arc(cx, cy, R, 0, 6.2832); x.clip();
  LAND.forEach((L, i) => {
    const px = cx + Math.cos(L.ang) * L.dist * R, py = cy + Math.sin(L.ang) * L.dist * R;
    x.save(); x.translate(px, py); x.rotate(L.ang);
    x.beginPath();
    L.pts.forEach((p, k) => (k ? x.lineTo(p[0] * R, p[1] * R) : x.moveTo(p[0] * R, p[1] * R)));
    x.closePath(); x.fillStyle = i % 2 ? 'rgba(96,150,110,0.40)' : 'rgba(130,148,108,0.34)'; x.fill();
    x.restore();
  });
  for (let i = 0; i < 7; i++) {
    const a = hash(i * 3.7) * 6.2832, d = .3 + hash(i * 5.1) * .55;
    const cxp = cx + Math.cos(a) * R * d, cyp = cy + Math.sin(a) * R * d * .9;
    x.globalAlpha = .16 + .1 * hash(i);
    x.strokeStyle = '#EAF4FF'; x.lineWidth = 8 + hash(i * 2) * 14; x.lineCap = 'round';
    x.beginPath(); x.arc(cxp, cyp, R * (.22 + .18 * hash(i * 9)), a, a + 1.6); x.stroke();
  }
  x.restore(); x.globalAlpha = 1;
  const h = x.createRadialGradient(cx - R * .35, cy - R * .38, 0, cx - R * .35, cy - R * .38, R * .8);
  h.addColorStop(0, 'rgba(210,235,255,0.22)'); h.addColorStop(1, 'rgba(210,235,255,0)');
  x.fillStyle = h; x.beginPath(); x.arc(cx, cy, R, 0, 6.2832); x.fill();
  const a2 = x.createRadialGradient(cx, cy, R * .9, cx, cy, R * 1.22);
  a2.addColorStop(0, 'rgba(110,200,255,0.25)'); a2.addColorStop(.45, 'rgba(90,170,255,0.10)'); a2.addColorStop(1, 'rgba(90,170,255,0)');
  x.fillStyle = a2; x.beginPath(); x.arc(cx, cy, R * 1.22, 0, 6.2832); x.fill();
  x.strokeStyle = 'rgba(150,220,255,0.5)'; x.lineWidth = 2;
  x.beginPath(); x.arc(cx, cy, R * .995, 0, 6.2832); x.stroke();
}

/* ============ 卫星 ============ */
function satellite(fr, x, y, rot, sc, a) {
  if (a <= .01) return;
  fr.g({ at: [x, y], rot, s: sc, a }, () => {
    fr.rect(-176, -20, 130, 40, { fill: '#0A2240', r: 5 });
    fr.rect(-176, -20, 130, 40, { color: '#3C7BB8', w: 1.4, a: .8 });
    for (let i = 1; i < 4; i++) fr.line(-176 + i * 32, -20, -176 + i * 32, 20, { w: .8, color: '#3C7BB8', a: .45 });
    fr.rect(46, -20, 130, 40, { fill: '#0A2240', r: 5 });
    fr.rect(46, -20, 130, 40, { color: '#3C7BB8', w: 1.4, a: .8 });
    for (let i = 1; i < 4; i++) fr.line(46 + i * 32, -20, 46 + i * 32, 20, { w: .8, color: '#3C7BB8', a: .45 });
    fr.rect(-30, -46, 60, 92, { fill: '#CFA04C', r: 8 });
    fr.rect(-30, -46, 60, 92, { color: '#F3D68E', w: 1.5, a: .7 });
    fr.ellipse(0, 62, 28, 11, { fill: '#8C99A8' });
  });
}

/* ============ 时钟 ============ */
function clock(fr, cx, cy, r, rate, col, t, a) {
  if (a <= .01) return;
  fr.g({ a }, () => {
    fr.circle(cx, cy, r, { color: col, w: 2.2, a: .75, glow: 10, glowA: .3 });
    fr.circle(cx, cy, r * .93, { color: col, w: 1, a: .3 });
    for (let i = 0; i < 60; i++) {
      const g = i / 60 * 6.2832 - Math.PI / 2, big = i % 5 === 0, r0 = big ? .84 : .91;
      fr.line(cx + Math.cos(g) * r * .955, cy + Math.sin(g) * r * .955, cx + Math.cos(g) * r * r0, cy + Math.sin(g) * r * r0,
        { w: big ? 2.4 : .9, color: col, a: big ? .75 : .35 });
    }
    const turns = t * rate;
    const hs = (turns % 1) * 6.2832 - Math.PI / 2;
    const hm = (turns / 12) * 6.2832 - Math.PI / 2;
    fr.line(cx, cy, cx + Math.cos(hs) * r * .62, cy + Math.sin(hs) * r * .62, { w: 2.2, color: col, a: .9, glow: 6, glowA: .3 });
    fr.line(cx, cy, cx + Math.cos(hm) * r * .36, cy + Math.sin(hm) * r * .36, { w: 4, color: col, a: .95 });
    fr.circle(cx, cy, 6, { fill: col });
  });
}

/* ============ 地点 ============ */
const E0 = { cx: 500, cy: 830, R: 520 };
function satPos(t) {
  const ang = -1.05 + 0.06 * t;
  return { x: E0.cx + 760 * Math.cos(ang), y: E0.cy + 360 * Math.sin(ang) };
}

/* ============ 镜 1 ============ */
function shot1(fr, t) {
  const a = fade(t, T.open, T.ein, .5, .5);
  if (a <= 0) return;
  const p = satPos(t);
  fr.g({ a }, () => {
    fr.comet(p.x, p.y, 220, 6, ICE, .55);
    satellite(fr, p.x, p.y, Math.atan2(E0.cy - p.y, E0.cx - p.x) + Math.PI / 2, 1.5, 1);
  });
}

/* ============ 镜 2 ============ */
function shot2(fr, t) {
  const a = ss(t, T.ein, T.ein + .8) * (1 - ss(t, T.einOut, T.einOut + .5));
  if (a <= 0) return;
  const cx = 1180, cy = 420;
  const k = ss(t, T.ein + .2, T.ein + 1.8);
  fr.g({ a }, () => {
    fr.glow(cx, cy, 170, GOLD, .22);
    const pk = ss(t, T.ein + .5, T.ein + 1.7);
    const okp = pk > 0 && photoCircle(fr, MIMG.ein, cx, cy, 100, pk);
    if (!okp) fr.glow(cx, cy, 120, GOLD, .2 * pk);
    fr.arc(cx, cy, 118, -Math.PI / 2, -Math.PI / 2 + 6.2832 * k, { color: GOLD, w: 2.4, a: .85, glow: 12, glowA: .45 });
    fr.circle(cx, cy, 140, { color: GOLD, w: .8, a: .3 });
    fr.text('爱因斯坦', cx, cy + 190, { font: 'serifl', size: 58, track: 8, color: INK });
    fr.text('ALBERT EINSTEIN · 1905 / 1915', cx, cy + 242, { font: 'mono', size: 20, track: 3, color: DIM });
    fr.text('PHOTO · ORREN JACK TURNER · 1947', cx, cy + 274, { font: 'mono', size: 15, track: 2, color: DIM, a: .8 });
    // 爱因斯坦的公式 E = mc²（约 7.2s 砸入）
    const fm = ss(t, T.ein + 2.7, T.ein + 3.7);
    if (fm > 0) {
      fr.g({ at: [1550, 430], s: lerp(1.6, 1, E.out3(fm)), a: clamp(fm * 3), blur: 20 * (1 - clamp(fm * 2)) }, () => {
        const w1 = fr.measure('E = mc', { font: 'latini', size: 116 });
        fr.text('E = mc', 0, 0, { font: 'latini', size: 116, color: GOLD, glow: 16, glowA: .4 });
        fr.text('2', w1 / 2 + 2, -46, { font: 'latini', size: 68, color: GOLD, align: 'l', glow: 12, glowA: .35 });
      });
      fr.text('1905 · 质能方程', 1550, 506, { font: 'serifr', size: 30, color: DIM, a: fm });
    }
  });
}

/* ============ 镜 4 信号 ============ */
function shot4(fr, t) {
  const a = fade(t, T.sig, T.nano, .5, .5);
  if (a <= 0) return;
  const sat = { x: 470, y: 270 }, phone = { x: 1340, y: 730 };
  fr.g({ a }, () => {
    const okp = photoCard(fr, MIMG.sat, sat.x, sat.y + 4, 400, 270, 12, 1);
    if (!okp) satellite(fr, sat.x, sat.y, 0.5, .85, 1);
    fr.text('GPS SATELLITE · NAVSTAR', sat.x, sat.y + 168, { font: 'mono', size: 16, track: 3, color: DIM });
    for (let i = 0; i < 4; i++) {
      const q = ((t - T.sig) * .9 + i / 4) % 1;
      const wx = lerp(sat.x, phone.x, q), wy = lerp(sat.y, phone.y, q);
      fr.circle(wx, wy, 8 + 30 * q, { color: '#FFB46B', a: .8 * (1 - q), w: 2.6, glow: 8, glowA: .4 });
    }
    fr.line(sat.x, sat.y, phone.x, phone.y, { w: 1.6, color: '#FFB46B', a: .35, dash: [6, 10] });
    fr.g({ at: [phone.x, phone.y] }, () => {
      fr.rect(-78, -140, 156, 280, { fill: '#132030', r: 18 });
      fr.rect(-78, -140, 156, 280, { color: '#7E93A6', w: 2, a: .85 });
      fr.rect(-62, -106, 124, 212, { fill: '#17405F', r: 8 });
      fr.circle(0, 122, 4, { fill: '#4A5A68' });
    });
    const fa = ss(t, T.sig + 2.4, T.sig + 3.2);
    if (fa > 0) {
      fr.text('时间差 × 光速 = 距离', 960, 470, { font: 'serifl', size: 78, track: 4, color: INK, a: fa, glow: 10, glowA: .25 });
      fr.text('TIME  ×  SPEED OF LIGHT  =  DISTANCE', 960, 542, { font: 'mono', size: 22, track: 4, color: DIM, a: fa });
    }
  });
}

/* ============ 镜 5 ============ */
function shot5(fr, t) {
  const a = fade(t, T.nano, T.nano + 6.1, .5, .5);
  if (a <= 0) return;
  const cy = 470;
  const k = ss(t, T.nano + .4, T.nano + 1.6);
  fr.g({ a }, () => {
    fr.text('1 微秒', 430, cy, { font: 'serifl', size: 138, color: INK });
    fr.text('=', 960, cy, { font: 'latin', size: 130, color: DIM });
    fr.text('300 米', 1430, cy, { font: 'serifl', size: 138, color: GOLD, glow: 16, glowA: .35 });
    fr.line(360, cy + 120, 360 + 1200 * k, cy + 120, { w: 2.2, color: ICE, a: .8, glow: 8, glowA: .3 });
    for (let i = 0; i <= 12; i++) {
      const x = 360 + i * 100;
      if (x > 360 + 1200 * k) break;
      fr.line(x, cy + 106, x, cy + 134, { w: 1.4, color: ICE, a: .5 });
    }
    fr.spark(360 + 1200 * k, cy + 120, 8, ICE, .9);
    fr.text('1 MICROSECOND  ≈  300 METRES', 960, cy + 190, { font: 'mono', size: 22, track: 5, color: DIM });
  });
}

/* ============ 镜 6 慢钟 ============ */
function shot6(fr, t) {
  const a = fade(t, T.sr, T.srOut, .5, .5);
  if (a <= 0) return;
  const slow = 1 - .55 * ss(t, T.sr + 1.6, T.sr + 4.6);
  fr.g({ a }, () => {
    clock(fr, 560, 500, 150, .3 * slow, ICE, t, 1);
    fr.text('卫星上的钟', 560, 700, { font: 'serifr', size: 34, color: ICE });
    clock(fr, 1360, 500, 150, .3, INK, t, 1);
    fr.text('地面的钟', 1360, 700, { font: 'serifr', size: 34, color: INK });
    const n = ss(t, T.sr + 2.6, T.sr + 3.6);
    if (n > 0) fr.text('−7 微秒 / 天', 960, 180, { font: 'serifl', size: 108, color: GOLD, a: n, glow: 18, glowA: .35 });
  });
}

/* ============ 镜 7 动钟变慢 ============ */
function shot7(fr, t) {
  const a = fade(t, T.srName, T.srNameOut, .5, .5);
  if (a <= 0) return;
  fr.g({ a }, () => {
    fr.circle(960, 470, 420, { color: INK, w: 1, a: .1 });
    fr.text('动钟变慢', 960, 450, { font: 'serifl', size: 190, track: 24, color: INK, glow: 16, glowA: .25 });
    fr.text('1905 · 狭义相对论', 960, 620, { font: 'serifr', size: 36, track: 6, color: DIM });
    fr.text('TIME  DILATION', 960, 672, { font: 'mono', size: 22, track: 8, color: DIM });
  });
}

/* ============ 镜 8 快钟 ============ */
function shot8(fr, t) {
  const a = fade(t, T.gr, T.grOut, .5, .5);
  if (a <= 0) return;
  const fast = 1 + .8 * ss(t, T.gr + 1.6, T.gr + 4.6);
  fr.g({ a }, () => {
    clock(fr, 560, 500, 150, .3 * fast, ICE, t, 1);
    fr.text('卫星上的钟', 560, 700, { font: 'serifr', size: 34, color: ICE });
    clock(fr, 1360, 500, 150, .3, INK, t, 1);
    fr.text('地面的钟', 1360, 700, { font: 'serifr', size: 34, color: INK });
    const n = ss(t, T.gr + 2.6, T.gr + 3.6);
    if (n > 0) fr.text('+45 微秒 / 天', 960, 180, { font: 'serifl', size: 108, color: GOLD, a: n, glow: 18, glowA: .35 });
  });
}

/* ============ 镜 9 引力弱·时间快 ============ */
function shot9(fr, t) {
  const a = fade(t, T.grName, T.grNameOut, .5, .5);
  if (a <= 0) return;
  fr.g({ a }, () => {
    fr.circle(960, 470, 420, { color: INK, w: 1, a: .1 });
    fr.text('引力弱 · 时间快', 960, 450, { font: 'serifl', size: 150, track: 18, color: INK, glow: 16, glowA: .25 });
    fr.text('1915 · 广义相对论', 960, 600, { font: 'serifr', size: 36, track: 6, color: DIM });
    fr.text('GRAVITATIONAL  TIME  DILATION', 960, 652, { font: 'mono', size: 22, track: 6, color: DIM });
  });
}

/* ============ 镜 10 净效应 ============ */
function shot10(fr, t) {
  const a = fade(t, T.net, T.netOut, .5, .5);
  if (a <= 0) return;
  const k = ss(t, T.net + .5, T.net + 1.8), k3 = ss(t, T.net + 2.6, T.net + 3.6);
  fr.g({ a }, () => {
    fr.text('−7', 560, 360, { font: 'latin', size: 220, color: ICE, a: k, glow: 14, glowA: .3 });
    fr.text('+45', 1360, 360, { font: 'latin', size: 220, color: GOLD, a: k, glow: 14, glowA: .3 });
    if (k3 > 0) fr.text('= 38 微秒 / 天', 960, 610, { font: 'serifl', size: 130, color: GOLD, a: k3, glow: 20, glowA: .4 });
  });
}

/* ============ 镜 11 高潮 ============ */
function shot11(fr, t) {
  const a = fade(t, T.boom, T.boomOut, .5, .5);
  if (a <= 0) return;
  const k1 = clamp((t - T.boom) / .45), k2 = clamp((t - (T.boom + 2.4)) / .45), k3 = clamp((t - (T.boom + 4.4)) / .5);
  fr.g({ a }, () => {
    if (k1 > 0) fr.g({ at: [960, 310], s: lerp(2.0, 1, E.out3(k1)), a: clamp(k1 * 3), blur: 22 * (1 - clamp(k1 * 2)) }, () => {
      fr.text('38 微秒', 0, 0, { font: 'serifl', size: 200, color: GOLD, glow: 24, glowA: .45 });
    });
    if (k2 > 0) fr.g({ at: [960, 480], s: lerp(2.0, 1, E.out3(k2)), a: clamp(k2 * 3), blur: 20 * (1 - clamp(k2 * 2)) }, () => {
      fr.text('× 光速', 0, 0, { font: 'serifr', size: 96, color: INK });
    });
    if (k3 > 0) fr.g({ at: [960, 660], s: lerp(2.2, 1, E.out3(k3)), a: clamp(k3 * 3), blur: 24 * (1 - clamp(k3 * 2)) }, () => {
      fr.text('= 11 公里 / 天', 0, 0, { font: 'serifl', size: 170, color: ROSE, glow: 24, glowA: .45 });
    });
  });
  const sw = seg(t, T.boom + 1.2, T.boom + 2.2);
  if (sw > 0 && sw < 1) {
    const x = lerp(-200, 2120, E.in2(sw));
    fr.rect(x - 300, 480, 340, 3, { fill: fr.grad(x - 300, 0, x + 40, 0, [[0, GOLD, 0], [.7, GOLD, .45], [1, '#FFFFFF', .9]]) });
  }
}

/* ============ 镜 12 调钟 ============ */
function shot12(fr, t) {
  const a = fade(t, T.tune, T.tuneOut, .5, .5);
  if (a <= 0) return;
  const k = ss(t, T.tune + 3.6, T.tune + 4.6);
  fr.g({ a }, () => {
    photoCard(fr, MIMG.clock, 330, 420, 320, 380, 12, 1);
    fr.text('NIST-F2 铯原子钟', 330, 640, { font: 'serifr', size: 28, color: DIM });
    fr.text('NIST · PUBLIC DOMAIN', 330, 678, { font: 'mono', size: 15, track: 3, color: DIM });
    if (k < 1) {
      fr.text('10.23', 1090, 430, { font: 'latin', size: 240, color: INK });
      fr.text('MHz', 1400, 462, { font: 'mono', size: 50, color: DIM });
    } else {
      fr.text('10.22999999543', 1070, 430, { font: 'latin', size: 110, color: GOLD, glow: 14, glowA: .3 });
      fr.text('MHz', 1520, 448, { font: 'mono', size: 40, color: DIM });
    }
    const n = ss(t, T.tune + 5.4, T.tune + 6.4);
    if (n > 0) fr.text('调慢 4.57 毫赫兹', 1090, 610, { font: 'serifl', size: 88, color: GOLD, a: n, glow: 16, glowA: .35 });
  });
}

/* ============ 镜 13 同步 ============ */
function shot13(fr, t) {
  const a = fade(t, T.sync, T.syncOut, .5, .5);
  if (a <= 0) return;
  fr.g({ a }, () => {
    clock(fr, 520, 520, 140, .3, ICE, t, 1);
    fr.text('卫星上的钟', 520, 700, { font: 'serifr', size: 32, color: ICE });
    clock(fr, 1400, 520, 140, .3, INK, t, 1);
    fr.text('地面的钟', 1400, 700, { font: 'serifr', size: 32, color: INK });
    const n = ss(t, T.sync + 1.2, T.sync + 2.2);
    if (n > 0) fr.text('同步', 960, 520, { font: 'serifl', size: 130, color: GOLD, a: n, glow: 18, glowA: .4 });
  });
}

/* ============ 镜 14-15 历史 ============ */
function shotHistory(fr, t) {
  const a = fade(t, T.hist, T.histOut, .5, .5);
  if (a <= 0) return;
  const y = 560, x0 = 260, x1 = 1660;
  fr.g({ a }, () => {
    fr.line(x0, y, x1, y, { w: 2, color: DIM, a: .5 });
    const x83 = lerp(x0, x1, .3), x00 = lerp(x0, x1, .72);
    const k1 = ss(t, T.hist + .6, T.hist + 1.4), k2 = ss(t, T.hist2 + .6, T.hist2 + 1.4);
    if (k1 > 0) {
      fr.circle(x83, y, 10 * k1, { fill: ROSE, glow: 12, glowA: .5 });
      fr.text('1983', x83, 410, { font: 'latin', size: 150, color: ROSE, a: k1, glow: 10, glowA: .3 });
      fr.text('客机被击落', x83, 500, { font: 'serifr', size: 46, color: INK, a: k1 });
      fr.text('KAL 007 · 269 人遇难', x83, 650, { font: 'mono', size: 24, track: 2, color: ROSE, a: k1 });
    }
    if (k2 > 0) {
      fr.circle(x00, y, 10 * k2, { fill: GOLD, glow: 12, glowA: .5 });
      fr.text('2000', x00, 410, { font: 'latin', size: 150, color: GOLD, a: k2, glow: 10, glowA: .3 });
      fr.text('军方关掉干扰', x00, 500, { font: 'serifr', size: 46, color: INK, a: k2 });
      const k3 = ss(t, T.hist2 + 2.2, T.hist2 + 3.2);
      if (k3 > 0) {
        fr.text('100 米 → 5 米', x00, 650, { font: 'serifl', size: 76, color: GOLD, a: k3, glow: 14, glowA: .3 });
        fr.text('SELECTIVE  AVAILABILITY  OFF', x00, 720, { font: 'mono', size: 20, track: 4, color: DIM, a: k3 });
      }
    }
  });
}

/* ============ 镜 16 手机里的爱因斯坦 ============ */
function shot16(fr, t) {
  const a = fade(t, T.close, T.closeOut, .5, .5);
  if (a <= 0) return;
  const p = { x: 1240, y: 720 };
  fr.g({ a }, () => {
    fr.g({ at: [p.x, p.y] }, () => {
      fr.rect(-78, -140, 156, 280, { fill: '#132030', r: 18 });
      fr.rect(-78, -140, 156, 280, { color: '#7E93A6', w: 2, a: .85 });
      fr.rect(-62, -106, 124, 212, { fill: '#17405F', r: 8 });
      fr.line(-46, -40, 30, -10, { w: 2, color: '#3C7BB8' });
      fr.line(-30, 20, 44, 48, { w: 2, color: '#3C7BB8' });
      fr.circle(16, 20, 7, { fill: ICE, glow: 8, glowA: .5 });
    });
    const ea = ss(t, T.close + 1.2, T.close + 2.0);
    if (ea > 0) {
      fr.glow(p.x, p.y - 230, 110, GOLD, .2 * ea);
      fr.circle(p.x, p.y - 230, 66, { color: GOLD, w: 2, a: .8 * ea });
      fr.text('爱因斯坦', p.x, p.y - 336, { font: 'serifl', size: 46, color: INK, a: ea });
    }
  });
}

/* ============ 镜 17 金句 ============ */
function shot17(fr, t) {
  const a = ss(t, T.final, T.final + 1.0) * (1 - ss(t, 132.3, 133.1));
  if (a <= 0) return;
  fr.g({ a }, () => {
    fr.text('差之毫厘，谬以千里', 960, 430, { font: 'serifl', size: 128, track: 16, color: GOLD, glow: 20, glowA: .4 });
    fr.text('A MISS BY A HAIR, A MISS BY A THOUSAND MILES', 960, 540, { font: 'mono', size: 24, track: 5, color: DIM });
  });
}

/* ============ 片尾：文献 + 图片来源 ============ */
function credits(fr, t) {
  const a = ss(t, T.credits, T.credits + 1.0);
  if (a <= 0) return;
  fr.g({ a }, () => {
    fr.text('参考文献 · REFERENCES', 960, 118, { font: 'serifm', size: 38, track: 10, color: GOLD });
    const refs = [
      'Ashby, N. Relativity in the Global Positioning System. Living Rev. Relativity 6, 1 (2003). DOI 10.12942/lrr-2003-1',
      'ESA Navipedia — Relativistic Clock Correction',
      '北斗卫星导航系统官网——《为什么要用相对论为 GPS 导航提供修正》',
      'NIST — Global Positioning System Receivers and Relativity (Technical Note 1385)',
    ];
    refs.forEach((s, i) => fr.text(s, 960, 188 + i * 44, { font: 'mono', size: 21, color: DIM }));
    fr.text('图片 · IMAGES', 960, 410, { font: 'serifm', size: 38, track: 10, color: GOLD });
    const pics = [
      '地球 —— NASA Apollo 17 · The Blue Marble (1972) · Public domain',
      '爱因斯坦 —— Orren Jack Turner (1947) · Wikimedia Commons · Public domain',
      'GPS 卫星 —— NavStar · Wikimedia Commons',
      '铯原子钟 —— NIST-F2 Cesium Fountain Clock · Public domain',
    ];
    pics.forEach((s, i) => fr.text(s, 960, 480 + i * 44, { font: 'mono', size: 21, color: DIM }));
    fr.text('音乐 · MUSIC', 960, 700, { font: 'serifm', size: 38, track: 10, color: GOLD });
    fr.text('Ambient Cinematic · NastelBom (Dmitrii Spis) · Pixabay', 960, 768, { font: 'mono', size: 21, color: DIM });
    fr.text('示意动画 · 非按比例 · 每一处数据均可追溯至上方文献', 960, 880, { font: 'serifr', size: 26, color: DIM });
  });
}

/* ============ 调度 ============ */
VK.film({
  dur: T.end, theme: 'night', meta: { title: '相对论' },
  draw(fr, t) {
    fr.look.bloom = .6;
    const st = ss(t, .1, 1.2);
    fr.look.bgo = { stars: .25 + 1.0 * st, tint: '#0A1730', core: 1 };

    const camZ = camAt(t);

    // Plate A：开场（0.4→4.5）与回场（129→133）用 Blender 3D 镜头，取不到帧自动退回 2D
    const pA = (t >= T.open && t < T.ein) ? plateAt(t - T.open) : null;
    const pB = (t >= T.final && t < T.credits) ? plateAt((t - T.final) % 4.0) : null;

    fr.look.under = x => {
      if (pA) x.drawImage(pA, 0, 0, 1920, 1080);
      const e1 = pA ? 0 : fade(t, T.open, T.ein, .5, .5);
      if (e1 > 0) { const k = ss(t, T.open, T.open + 1.8); x.save(); x.globalAlpha = e1; earth(x, E0.cx, E0.cy + (1 - E.out3(k)) * 200, E0.R * (.8 + .2 * E.out3(k)), t); x.restore(); }
      const e2 = fade(t, T.ein, T.einOut, .5, .5);
      if (e2 > 0) { x.save(); x.globalAlpha = .35 * e2; earth(x, E0.cx, E0.cy, E0.R, t); x.restore(); }
      if (pB) { x.drawImage(pB, 0, 0, 1920, 1080); x.fillStyle = 'rgba(2,5,12,0.42)'; x.fillRect(0, 0, 1920, 1080); }
      // 底部压暗，保证字幕可读
      const sg = x.createLinearGradient(0, 700, 0, 1080);
      sg.addColorStop(0, 'rgba(2,5,12,0)'); sg.addColorStop(.55, 'rgba(2,5,12,0.55)'); sg.addColorStop(1, 'rgba(2,5,12,0.92)');
      x.fillStyle = sg; x.fillRect(0, 690, 1920, 390);
    };

    const x = fr.x;
    x.save();
    x.translate(960, 540); x.scale(camZ, camZ); x.translate(-960, -540);
    let jx = 0, jy = 0;
    [[T.boom, 18], [T.boom + 4.4, 26], [T.ein + .35, 11], [T.sr + 2.6, 14], [T.gr + 2.6, 14], [T.net + 2.6, 14],
     [T.tune + 3.6, 12], [T.tune + 5.4, 12], [T.sync + 1.2, 12], [T.hist + .6, 11], [T.hist2 + .6, 11], [T.hist2 + 2.2, 11],
     [T.close + 1.2, 11], [T.final + .2, 13]].forEach(([t0, amp]) => { const s = jitter(t, t0, amp, .38); jx += s[0]; jy += s[1]; });
    x.translate(jx, jy);

    if (t < T.ein + .6) { if (!pA) shot1(fr, t); }
    if (t >= T.ein && t < T.einOut + .6) shot2(fr, t);
    if (t >= T.sig && t < T.nano + .5) shot4(fr, t);
    if (t >= T.nano && t < T.sr + .5) shot5(fr, t);
    if (t >= T.sr && t < T.srOut + .5) shot6(fr, t);
    if (t >= T.srName && t < T.srNameOut + .5) shot7(fr, t);
    if (t >= T.gr && t < T.grOut + .5) shot8(fr, t);
    if (t >= T.grName && t < T.grNameOut + .5) shot9(fr, t);
    if (t >= T.net && t < T.netOut + .5) shot10(fr, t);
    if (t >= T.boom && t < T.boomOut + .5) shot11(fr, t);
    if (t >= T.tune && t < T.tuneOut + .5) shot12(fr, t);
    if (t >= T.sync && t < T.syncOut + .5) shot13(fr, t);
    if (t >= T.hist && t < T.histOut + .5) shotHistory(fr, t);
    if (t >= T.close && t < T.closeOut + .5) shot16(fr, t);
    if (t >= T.final) shot17(fr, t);
    if (t >= T.credits) credits(fr, t);

    x.restore();

    // 高潮：闪光 + 冲击波
    K.flash(fr, t, T.boom, { fall: .5, color: '#FFE7B0', peak: .3 });
    K.flash(fr, t, T.boom + 4.4, { fall: .55, color: '#FFD8DC', peak: .3 });
    K.ripple(fr, t, T.boom, 960, 310, { r0: 30, r1: 920, dur: 1.0, color: GOLD });
    K.ripple(fr, t, T.boom + 4.4, 960, 660, { r0: 30, r1: 1040, dur: 1.1, color: ROSE });
    K.flash(fr, t, T.net + 2.6, { fall: .4, color: '#FFE7B0', peak: .22 });

    if (t >= T.title && t < T.titleEnd + 1) {
      K.titleNight(fr, (t - T.title) * 1.8, { zh: '相对论', sub: '你的导航', en: 'RELATIVITY · IN YOUR POCKET', a: 1, cy: 440 });
    }
    K.chapterMark(fr, t, MARKS, T.end);
    fr.sfx(T.boom, 'thud', { gain: .85 });
    fr.sfx(T.boom + 4.4, 'thud', { gain: .9 });
    fr.sfx(T.net + 2.6, 'tock', { gain: .6 });
    fr.sfx(T.tune + 3.6, 'tock', { gain: .6 });
    fr.sfx(T.sync + 1.2, 'tock', { gain: .6 });
    K.subs(fr, t, SUBS, 'night');
  },
});
})();
