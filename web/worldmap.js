// World map drawn with WebGL2: a relief texture on a latitude/longitude mesh that is a flat map
// (Natural Earth projection) when zoomed in and curls into a globe when zoomed out past the whole world.
//
// Textures (web/map/, built by tools/worldmap/): relief.webp (equirectangular relief, ocean and borders)
// and regions.png (region id x 32 per pixel, ids in REGION_ORDER). Tints, hover, the selected outline and
// region picking all come from the region id texture, so flat map and globe behave the same.
(function () {
'use strict';

const REGION_ORDER = ['north_america', 'latin_america', 'europe', 'middle_east', 'africa', 'south_asia', 'east_asia'];
const LABEL_AT = {          // [longitude, latitude] of each region's label
  north_america: [-100, 50], latin_america: [-60, -10], europe: [32, 57], middle_east: [22, 28],
  africa: [22, 2], south_asia: [78, 22], east_asia: [110, 36],
};
const LAT_TOP = 84, LAT_BOTTOM = -58;      // the flat map's crop
const Z_MIN = 0.4, Z_MAX = 4;              // zoom: 1 = the whole flat map fits
const Z_GLOBE = 0.72;                      // at and below this the map is a globe; between it and 1 it morphs
const GLOBE_FILL = 0.9;                    // globe diameter at Z_GLOBE, as a share of the pane's smaller side

const rad = d => d * Math.PI / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const wrapPi = a => a - 2 * Math.PI * Math.floor((a + Math.PI) / (2 * Math.PI));
// Natural Earth projection (Šavrič et al.); the GLSL copy below must match.
const fx = p => { const p2 = p * p, p4 = p2 * p2; return 0.870700 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)); };
const fy = p => { const p2 = p * p, p4 = p2 * p2; return p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))); };
const dfy = p => { const p2 = p * p, p4 = p2 * p2; return 1.007226 + p2 * (3 * 0.015085 + p4 * (7 * -0.044475 + 9 * 0.028874 * p2 - 11 * 0.005916 * p4)); };
function invY(y) { let p = y; for (let i = 0; i < 12; i++) p -= (fy(p) - y) / dfy(p); return clamp(p, -Math.PI / 2, Math.PI / 2); }
const WF = 2 * Math.PI * fx(0), Y_TOP = fy(rad(LAT_TOP)), Y_BOT = fy(rad(LAT_BOTTOM)), HF = Y_TOP - Y_BOT;
const LAT_MID = invY((Y_TOP + Y_BOT) / 2);

const GLSL_PROJ = `
float fx(float p) { float p2 = p * p, p4 = p2 * p2; return 0.870700 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)); }
float fy(float p) { float p2 = p * p, p4 = p2 * p2; return p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))); }`;

const VS_MAP = `#version 300 es
in vec2 a_ll;                       // longitude relative to the view centre, latitude (radians)
uniform float u_t, u_lat0, u_yc, u_R, u_xoff, u_zscale;
uniform vec2 u_scale;               // world units -> clip space
out vec2 v_ll; out float v_nz;
${GLSL_PROJ}
void main() {
  float u = a_ll.x, lat = a_ll.y, c = cos(lat);
  vec3 pf = vec3(u * fx(lat) + u_xoff, fy(lat) - u_yc, 0.0);
  vec3 s = vec3(c * sin(u), sin(lat), c * cos(u));
  float cl = cos(u_lat0), sl = sin(u_lat0);
  float nz = s.y * sl + s.z * cl;
  vec3 ps = u_R * vec3(s.x, s.y * cl - s.z * sl, nz);
  vec3 p = mix(pf, ps, u_t);
  v_ll = a_ll; v_nz = nz;
  gl_Position = vec4(p.x * u_scale.x, p.y * u_scale.y, -p.z * u_zscale, 1.0);
}`;

const FS_MAP = `#version 300 es
precision highp float;
in vec2 v_ll; in float v_nz;
uniform sampler2D u_relief, u_ids;
uniform float u_lon0, u_t, u_latTop, u_latBot, u_hoverMix;
uniform vec4 u_tint[8];
uniform int u_sel, u_hover, u_pick;
out vec4 o;
const float PI = 3.14159265359;
int idAt(vec2 uv) { return int(floor(texture(u_ids, vec2(fract(uv.x), clamp(uv.y, 0.0, 1.0))).r * 255.0 / 32.0 + 0.5)); }
void main() {
  if (v_ll.y > u_latTop || v_ll.y < u_latBot) discard;
  vec2 uv = vec2((v_ll.x + u_lon0) / (2.0 * PI) + 0.5, 0.5 - v_ll.y / PI);
  vec2 dx = dFdx(uv), dy = dFdy(uv);
  int id = idAt(uv);
  if (u_pick == 1) { o = vec4(float(id) / 255.0, 0.0, 0.0, 1.0); return; }
  vec3 col = textureGrad(u_relief, vec2(fract(uv.x), uv.y), dx, dy).rgb;
  if (id > 0) {
    vec4 tn = u_tint[id];
    col = mix(col, tn.rgb, tn.a);
    if (id == u_hover) col = mix(col, vec3(1.0, 0.97, 0.9), u_hoverMix);
  }
  // outlines, measured in screen pixels: thin dark lines between regions, a white one round the selection
  bool border = false, sel = false;
  for (int k = 0; k < 4; k++) {
    vec2 d = k == 0 ? dx : k == 1 ? -dx : k == 2 ? dy : -dy;
    int n = idAt(uv + d * 0.75);
    if (n != id && n > 0 && id > 0) border = true;
    int m = idAt(uv + d * 1.6);
    if (u_sel > 0 && m != id && (m == u_sel || id == u_sel)) sel = true;
  }
  if (border) col = mix(col, vec3(0.11, 0.16, 0.21), 0.6);
  if (sel) col = vec3(1.0);
  col *= mix(1.0, 0.42 + 0.58 * smoothstep(-0.05, 0.9, v_nz), u_t);   // globe: darker towards the rim
  o = vec4(col, 1.0);
}`;

const VS_QUAD = `#version 300 es
in vec2 a_p; void main() { gl_Position = vec4(a_p, 0.0, 1.0); }`;
const FS_ATMO = `#version 300 es
precision highp float;
uniform vec2 u_center; uniform float u_r, u_t;
out vec4 o;
void main() {
  float d = length(gl_FragCoord.xy - u_center) / u_r;
  float a = d > 1.0 ? 0.75 * exp(-(d - 1.0) * 16.0) : 0.4 * smoothstep(0.82, 1.0, d);
  a *= smoothstep(0.65, 1.0, u_t);    // only once the map is (nearly) a sphere
  o = vec4(vec3(0.42, 0.66, 0.92) * a, a);
}`;

function compile(gl, vs, fs) {
  const p = gl.createProgram();
  for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    gl.attachShader(p, s);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {};
  const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const name = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[name] = gl.getUniformLocation(p, name); }
  return { p, u };
}

function loadImage(src) {
  return new Promise((ok, fail) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => fail(new Error('cannot load ' + src)); im.src = src; });
}

const SVGNS = 'http://www.w3.org/2000/svg';
const ICON_GLOBE = '<svg viewBox="0 0 16 16" width="14" height="14"><circle cx="8" cy="8" r="6.2" fill="none" stroke="currentColor" stroke-width="1.4"/><ellipse cx="8" cy="8" rx="2.6" ry="6.2" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M2 8h12" stroke="currentColor" stroke-width="1.2"/></svg>';
const ICON_FLAT = '<svg viewBox="0 0 16 16" width="14" height="14"><rect x="1.8" y="3.5" width="12.4" height="9" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5 6.5c1.5-1 2.5 1 4 0M7 10c1.2-.8 2.5.6 3.6 0" fill="none" stroke="currentColor" stroke-width="1.1"/></svg>';

class WorldMap {
  constructor(wrap, { onHover, onClick } = {}) {
    this.wrap = wrap; this.onHover = onHover || (() => {}); this.onClick = onClick || (() => {});
    this.view = { lon0: 0, lat: LAT_MID, z: 1 };
    this.regions = {}; this.terrain = true; this.selected = null; this.hover = 0;
    this.canvas = document.createElement('canvas');
    this.canvas.className = 'mapGl';
    this.labels = document.createElementNS(SVGNS, 'svg');
    this.labels.setAttribute('class', 'mapLabels');
    wrap.prepend(this.labels); wrap.prepend(this.canvas);
    const gl = this.gl = this.canvas.getContext('webgl2', { antialias: true, premultipliedAlpha: true, alpha: true });
    if (!gl) { wrap.insertAdjacentHTML('afterbegin', '<p class="muted mapNoGl">The world map needs WebGL2, which this browser does not offer.</p>'); return; }
    this.buildControls();
    this.buildLabels();
    this.init();
    this.bind();
    new ResizeObserver(() => this.render()).observe(wrap);
    this.ready = this.loadTextures().then(() => this.render()).catch(e => console.error(e));
  }

  // ------------------------------------------------------------ setup
  init() {
    const gl = this.gl;
    this.map = compile(gl, VS_MAP, FS_MAP);
    this.atmo = compile(gl, VS_QUAD, FS_ATMO);
    // 1-degree latitude/longitude grid
    const NX = 360, NY = 180, ll = new Float32Array((NX + 1) * (NY + 1) * 2);
    let k = 0;
    for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { ll[k++] = rad(i - 180); ll[k++] = rad(90 - j); }
    const idx = new Uint16Array(NX * NY * 6);
    k = 0;
    for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1;
      idx.set([a, c, b, b, c, d], k); k += 6;
    }
    this.nIdx = idx.length;
    this.vaoMap = gl.createVertexArray(); gl.bindVertexArray(this.vaoMap);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, ll, gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(this.map.p, 'a_ll');
    gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    this.vaoQuad = gl.createVertexArray(); gl.bindVertexArray(this.vaoQuad);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const ql = gl.getAttribLocation(this.atmo.p, 'a_p');
    gl.enableVertexAttribArray(ql); gl.vertexAttribPointer(ql, 2, gl.FLOAT, false, 0, 0);
    gl.bindVertexArray(null);
    // picking target: the region id under the pointer
    this.pickFb = gl.createFramebuffer();
    this.pickColor = gl.createRenderbuffer(); this.pickDepth = gl.createRenderbuffer();
    this.pickSize = [0, 0];
  }

  async loadTextures() {
    const gl = this.gl, max = gl.getParameter(gl.MAX_TEXTURE_SIZE);
    const [relief, ids] = await Promise.all([loadImage('/static/map/relief.webp'), loadImage('/static/map/regions.png')]);
    const fit = (im, smoothing) => {           // shrink to the GPU's limit if needed
      if (im.width <= max) return im;
      const c = document.createElement('canvas'); c.width = max; c.height = max / 2;
      const x = c.getContext('2d'); x.imageSmoothingEnabled = smoothing; x.drawImage(im, 0, 0, c.width, c.height);
      return c;
    };
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    this.texRelief = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, this.texRelief);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, fit(relief, true));
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    this.texIds = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, this.texIds);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, fit(ids, false));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    this.loaded = true;
  }

  buildControls() {
    const box = document.createElement('div');
    box.className = 'mapCtl';
    box.innerHTML = `<button data-z="in" title="Zoom in">+</button><button data-z="out" title="Zoom out">−</button>
      <button data-z="globe" title="Globe">${ICON_GLOBE}</button><button data-z="home" title="Whole map">${ICON_FLAT}</button>`;
    box.addEventListener('pointerdown', e => e.stopPropagation());
    box.addEventListener('click', e => {
      e.stopPropagation();
      const b = e.target.closest('button'); if (!b) return;
      const z = this.view.z;
      if (b.dataset.z === 'in') this.animate({ z: clamp(z * 1.6, Z_MIN, Z_MAX) });
      if (b.dataset.z === 'out') this.animate({ z: clamp(z / 1.6, Z_MIN, Z_MAX) });
      if (b.dataset.z === 'globe') this.animate({ z: 0.6 });
      if (b.dataset.z === 'home') this.animate({ z: 1, lon0: 0, lat: LAT_MID });
    });
    this.wrap.appendChild(box);
  }

  buildLabels() {
    this.labelEls = {};
    for (const id of REGION_ORDER) {
      const g = document.createElementNS(SVGNS, 'g');
      g.innerHTML = '<text class="rlabel" text-anchor="middle"></text><text class="rvalue" text-anchor="middle" y="16"></text>';
      this.labels.appendChild(g);
      this.labelEls[id] = g;
    }
  }

  // ------------------------------------------------------------ public
  // regions: {id: {name, value (text or ''), tint: [r, g, b] in 0..255 or null}}
  setView({ terrain, regions, selected }) {
    this.terrain = terrain; this.regions = regions; this.selected = selected;
    this.labels.classList.toggle('terrain', terrain);
    for (const id of REGION_ORDER) {
      const r = regions[id] || {}, [name, value] = this.labelEls[id].children;
      name.textContent = r.name || '';
      value.textContent = r.value || '';
    }
    this.render();
  }

  // ------------------------------------------------------------ view maths
  frame() {
    const cw = this.wrap.clientWidth, ch = this.wrap.clientHeight;
    const s = Math.min(cw / WF, ch / HF);                    // css px per world unit at zoom 1
    const R = GLOBE_FILL * Math.min(cw, ch) / (2 * Z_GLOBE * s);
    const z = this.view.z, t = smooth((1 - z) / (1 - Z_GLOBE));
    // the flat map can't be scrolled past its top or bottom; the globe tilts freely
    const hh = ch / (2 * s * z);
    const yLo = Y_BOT + hh, yHi = Y_TOP - hh;
    const yFlat = yLo <= yHi ? clamp(fy(this.view.lat), yLo, yHi) : (Y_TOP + Y_BOT) / 2;
    const lat = t >= 1 ? this.view.lat : t <= 0 ? invY(yFlat) : invY(yFlat) + (this.view.lat - invY(yFlat)) * t;
    return { cw, ch, s, R, z, t, lat, yc: fy(lat), k: s * z };
  }

  // screen position of a point, and whether it is on the visible side
  project(lon, lat, f) {
    const u = wrapPi(rad(lon) - this.view.lon0), p = rad(lat), c = Math.cos(p);
    const sx = c * Math.sin(u), sy = Math.sin(p), sz = c * Math.cos(u);
    const cl = Math.cos(f.lat), sl = Math.sin(f.lat), nz = sy * sl + sz * cl;
    const x = u * fx(p) * (1 - f.t) + f.R * sx * f.t;
    const y = (fy(p) - f.yc) * (1 - f.t) + f.R * (sy * cl - sz * sl) * f.t;
    return { x: f.cw / 2 + x * f.k, y: f.ch / 2 - y * f.k, front: f.t < 0.5 || nz > 0.25 };
  }

  pan(dx, dy) {
    const f = this.frame(), v = this.view;
    if (f.t < 0.5) {
      v.lon0 = wrapPi(v.lon0 - dx / (f.k * fx(f.lat)));
      v.lat = invY(clamp(f.yc + dy / f.k, fy(-Math.PI / 2), fy(Math.PI / 2)));
    } else {
      v.lon0 = wrapPi(v.lon0 - dx / (f.k * f.R));
      v.lat = clamp(f.lat + dy / (f.k * f.R), rad(-85), rad(85));
    }
    this.clampFlat();
    this.render();
  }

  // zoom by `factor`, keeping the point under (mx, my) in place on the flat map
  zoomAt(factor, mx, my) {
    const v = this.view, f = this.frame(), z2 = clamp(v.z * factor, Z_MIN, Z_MAX);
    if (f.t < 0.5 && mx != null) {
      const shrink = 1 - v.z / z2, wx = (mx - f.cw / 2) / f.k, wy = -(my - f.ch / 2) / f.k;
      v.lon0 = wrapPi(v.lon0 + wx * shrink / fx(f.lat));
      v.lat = invY(clamp(f.yc + wy * shrink, fy(-Math.PI / 2), fy(Math.PI / 2)));
    }
    v.z = z2;
    this.clampFlat();
    this.render();
  }

  // on the flat map, keep the stored centre inside the map's top and bottom limits
  clampFlat() { const f = this.frame(); if (f.t === 0) this.view.lat = f.lat; }

  animate(to, ms = 450) {
    const from = { ...this.view }, t0 = performance.now();
    if (to.lon0 != null) to.lon0 = from.lon0 + wrapPi(to.lon0 - from.lon0);
    cancelAnimationFrame(this.anim);
    const step = now => {
      const a = smooth((now - t0) / ms);
      for (const k of Object.keys(to)) this.view[k] = from[k] + (to[k] - from[k]) * a;
      this.render();
      if (a < 1) this.anim = requestAnimationFrame(step); else this.clampFlat();
    };
    this.anim = requestAnimationFrame(step);
  }

  // ------------------------------------------------------------ input
  bind() {
    const c = this.canvas, pts = new Map();
    let moved = false, pinch = 0;
    const pos = e => { const b = c.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
    c.addEventListener('pointerdown', e => {
      try { c.setPointerCapture(e.pointerId); } catch { /* pointer already gone */ }
      pts.set(e.pointerId, pos(e)); moved = false;
      cancelAnimationFrame(this.anim);
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); }
    });
    c.addEventListener('pointermove', e => {
      const p = pos(e);
      if (!pts.has(e.pointerId)) {        // hover: pick at most once a frame
        const first = !this.hoverReq;
        this.hoverReq = [p, e];
        if (first) requestAnimationFrame(() => { const [q, ev] = this.hoverReq; this.hoverReq = null; this.hoverAt(q, ev); });
        return;
      }
      const last = pts.get(e.pointerId);
      pts.set(e.pointerId, p);
      if (pts.size === 2) {
        const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch) this.zoomAt(d / pinch, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
        pinch = d; moved = true; return;
      }
      if (!moved && Math.hypot(p[0] - last[0], p[1] - last[1]) < 3) { pts.set(e.pointerId, last); return; }
      moved = true; c.classList.add('drag');
      this.setHover(0); this.onHover(null);
      this.pan(p[0] - last[0], p[1] - last[1]);
    });
    const up = e => {
      if (!pts.has(e.pointerId)) return;
      pts.delete(e.pointerId); c.classList.remove('drag');
      if (!moved && pts.size === 0 && e.type === 'pointerup') {
        const id = this.pick(...pos(e));
        this.onClick(id);
      }
      if (pts.size < 2) pinch = 0;
    };
    c.addEventListener('pointerup', up);
    c.addEventListener('pointercancel', up);
    c.addEventListener('pointerleave', () => { if (!pts.size) { this.setHover(0); this.onHover(null); } });
    c.addEventListener('wheel', e => {
      e.preventDefault();
      cancelAnimationFrame(this.anim);
      const d = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
      this.zoomAt(Math.exp(-d * 0.0018), ...pos(e));
    }, { passive: false });
    c.addEventListener('dblclick', e => { const [x, y] = pos(e); this.zoomAt(1.8, x, y); });
  }

  hoverAt([x, y], e) {
    const id = this.pick(x, y);
    this.setHover(id ? REGION_ORDER.indexOf(id) + 1 : 0);
    this.onHover(id, e);
  }

  setHover(n) { if (n !== this.hover) { this.hover = n; this.render(); } }

  // ------------------------------------------------------------ drawing
  render() {
    if (this.raf || !this.gl) return;
    this.raf = requestAnimationFrame(() => { this.raf = 0; this.draw(); });
  }

  draw(pick) {
    const gl = this.gl, f = this.frame(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (!pick) {
      const w = Math.round(f.cw * dpr), h = Math.round(f.ch * dpr);
      if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
      this.labels.setAttribute('width', f.cw); this.labels.setAttribute('height', f.ch);
      this.placeLabels(f);
    }
    gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    if (!this.loaded) return;
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND);
    const { p, u } = this.map;
    gl.useProgram(p);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.texRelief); gl.uniform1i(u.u_relief, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.texIds); gl.uniform1i(u.u_ids, 1);
    gl.uniform1f(u.u_t, f.t); gl.uniform1f(u.u_lat0, f.lat); gl.uniform1f(u.u_yc, f.yc); gl.uniform1f(u.u_R, f.R);
    gl.uniform1f(u.u_zscale, 0.25 / Math.max(f.R, HF));
    gl.uniform2f(u.u_scale, 2 * f.k / f.cw, 2 * f.k / f.ch);
    gl.uniform1f(u.u_lon0, this.view.lon0);
    gl.uniform1f(u.u_latTop, f.t >= 1 ? 9 : rad(LAT_TOP + (90 - LAT_TOP) * f.t));
    gl.uniform1f(u.u_latBot, f.t >= 1 ? -9 : rad(LAT_BOTTOM + (-90 - LAT_BOTTOM) * f.t));
    const tints = new Float32Array(32);
    REGION_ORDER.forEach((id, i) => {
      const r = this.regions[id];
      if (r && r.tint) tints.set([r.tint[0] / 255, r.tint[1] / 255, r.tint[2] / 255, this.hover === i + 1 ? 0.88 : 0.72], (i + 1) * 4);
    });
    gl.uniform4fv(u.u_tint, tints);
    gl.uniform1i(u.u_sel, this.selected ? REGION_ORDER.indexOf(this.selected) + 1 : 0);
    gl.uniform1i(u.u_hover, this.hover);
    gl.uniform1f(u.u_hoverMix, this.terrain ? 0.14 : 0);
    gl.uniform1i(u.u_pick, pick ? 1 : 0);
    gl.bindVertexArray(this.vaoMap);
    // the flat map repeats sideways when the pane is wider than the world
    const copies = f.t === 0 ? Math.ceil((f.cw / f.k / WF - 1) / 2) : 0;
    for (let i = -copies; i <= copies; i++) {
      gl.uniform1f(u.u_xoff, i * WF);
      gl.drawElements(gl.TRIANGLES, this.nIdx, gl.UNSIGNED_SHORT, 0);
    }
    if (!pick && f.t > 0) {
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(this.atmo.p);
      gl.uniform2f(this.atmo.u.u_center, this.canvas.width / 2, this.canvas.height / 2);
      gl.uniform1f(this.atmo.u.u_r, f.R * f.k * dpr);
      gl.uniform1f(this.atmo.u.u_t, f.t);
      gl.bindVertexArray(this.vaoQuad);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    gl.bindVertexArray(null);
  }

  placeLabels(f) {
    for (const id of REGION_ORDER) {
      const [lon, lat] = LABEL_AT[id], q = this.project(lon, lat, f);
      const show = q.front && q.x > -40 && q.x < f.cw + 40 && q.y > -10 && q.y < f.ch + 10;
      const g = this.labelEls[id];
      g.setAttribute('transform', `translate(${q.x.toFixed(1)},${q.y.toFixed(1)})`);
      g.style.display = show ? '' : 'none';
    }
  }

  // region id under a point of the canvas (css px), or null
  pick(x, y) {
    if (!this.loaded) return null;
    const gl = this.gl, w = this.canvas.width, h = this.canvas.height, dpr = w / this.wrap.clientWidth;
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.pickFb);
    if (this.pickSize[0] !== w || this.pickSize[1] !== h) {
      gl.bindRenderbuffer(gl.RENDERBUFFER, this.pickColor); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, w, h);
      gl.bindRenderbuffer(gl.RENDERBUFFER, this.pickDepth); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, this.pickColor);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.pickDepth);
      this.pickSize = [w, h];
    }
    const px = clamp(Math.floor(x * dpr), 0, w - 1), py = clamp(Math.floor(h - y * dpr), 0, h - 1);
    gl.enable(gl.SCISSOR_TEST); gl.scissor(px, py, 1, 1);
    this.draw(true);
    gl.disable(gl.SCISSOR_TEST);
    const out = new Uint8Array(4);
    gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, out);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return out[3] && out[0] ? REGION_ORDER[out[0] - 1] || null : null;
  }
}

window.WorldMap = WorldMap;
})();
