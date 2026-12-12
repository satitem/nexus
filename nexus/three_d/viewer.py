"""nexus/three_d/viewer.py — kendi başına çalışan WebGL1 görüntüleyici (dış istek yok).

`viewer_js()` yeniden kullanılabilir betiği döndürür:
    var v = window.NexusViewer.mount(canvas, sceneJson, {autoRotate: true, wireframe: false,
                                                          background: [r, g, b], onError: fn});
    v.dispose();
`viewer_html(scene)` tam HTML sayfası üretir (satır içi JSON + satır içi JS, Türkçe arayüz).
"""

from __future__ import annotations

import html
import json
import re
from typing import Any, Dict

from .mesh import Scene

_JS = r"""
(function () {
  'use strict';
  if (typeof window === 'undefined') { return; }
  if (window.NexusViewer && window.NexusViewer.version) { return; }

  var VS = 'attribute vec3 aPos;\nattribute vec3 aNor;\nuniform mat4 uMVP;\n' +
    'varying vec3 vNor;\nvarying vec3 vPos;\n' +
    'void main(){ vNor = aNor; vPos = aPos; gl_Position = uMVP * vec4(aPos, 1.0); }';
  var FS = 'precision mediump float;\nvarying vec3 vNor;\nvarying vec3 vPos;\n' +
    'uniform vec3 uColor;\nuniform vec3 uEye;\nuniform vec3 uKey;\nuniform vec3 uFill;\n' +
    'uniform float uEmissive;\nuniform float uSpec;\n' +
    'void main(){\n' +
    '  vec3 n = normalize(vNor);\n  vec3 v = normalize(uEye - vPos);\n' +
    '  float d1 = max(dot(n, uKey), 0.0);\n  float d2 = max(dot(n, uFill), 0.0);\n' +
    '  float rim = 1.0 - abs(dot(n, v));\n' +
    '  float lit = 0.30 + 0.10 * n.y + 0.66 * d1 + 0.16 * d2 + 0.18 * rim * rim * rim;\n' +
    '  vec3 h = normalize(uKey + v);\n  float sp = pow(max(dot(n, h), 0.0), 32.0) * uSpec;\n' +
    '  vec3 c = uColor * lit + vec3(sp);\n  c = mix(c, uColor, uEmissive);\n' +
    '  gl_FragColor = vec4(c, 1.0);\n}';
  var LVS = 'attribute vec3 aPos;\nuniform mat4 uMVP;\nvoid main(){ gl_Position = uMVP * vec4(aPos, 1.0); }';
  var LFS = 'precision mediump float;\nuniform vec4 uColor;\nvoid main(){ gl_FragColor = uColor; }';

  function mat4Persp(fovy, aspect, near, far) {
    var f = 1.0 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return [f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0];
  }
  function mat4LookAt(e, c, up) {
    var zx = e[0] - c[0], zy = e[1] - c[1], zz = e[2] - c[2];
    var l = Math.sqrt(zx * zx + zy * zy + zz * zz) || 1; zx /= l; zy /= l; zz /= l;
    var xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx;
    l = Math.sqrt(xx * xx + xy * xy + xz * xz) || 1; xx /= l; xy /= l; xz /= l;
    var yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    return [xx, yx, zx, 0, xy, yy, zy, 0, xz, yz, zz, 0,
      -(xx * e[0] + xy * e[1] + xz * e[2]), -(yx * e[0] + yy * e[1] + yz * e[2]), -(zx * e[0] + zy * e[1] + zz * e[2]), 1];
  }
  function mat4Mul(a, b) {
    var o = new Array(16), i, j, k, s;
    for (i = 0; i < 4; i++) {
      for (j = 0; j < 4; j++) {
        s = 0;
        for (k = 0; k < 4; k++) { s += a[k * 4 + j] * b[i * 4 + k]; }
        o[i * 4 + j] = s;
      }
    }
    return o;
  }
  function norm3(x, y, z) { var l = Math.sqrt(x * x + y * y + z * z) || 1; return [x / l, y / l, z / l]; }

  function buildPart(p, creaseCos) {
    var P = p.positions || [], I = p.indices || [];
    var nt = Math.floor(I.length / 3), nv = Math.floor(P.length / 3);
    var fn = new Float32Array(nt * 3), fw = new Float32Array(nt * 3), t, k;
    var inc = new Array(nv);
    for (t = 0; t < nt; t++) {
      var a = I[3 * t], b = I[3 * t + 1], c = I[3 * t + 2];
      var ux = P[3 * b] - P[3 * a], uy = P[3 * b + 1] - P[3 * a + 1], uz = P[3 * b + 2] - P[3 * a + 2];
      var vx = P[3 * c] - P[3 * a], vy = P[3 * c + 1] - P[3 * a + 1], vz = P[3 * c + 2] - P[3 * a + 2];
      var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      fw[3 * t] = nx; fw[3 * t + 1] = ny; fw[3 * t + 2] = nz;
      var n = norm3(nx, ny, nz); fn[3 * t] = n[0]; fn[3 * t + 1] = n[1]; fn[3 * t + 2] = n[2];
      for (k = 0; k < 3; k++) {
        var vi = I[3 * t + k];
        if (!inc[vi]) { inc[vi] = []; }
        inc[vi].push(t);
      }
    }
    var pos = new Float32Array(nt * 9), nor = new Float32Array(nt * 9);
    for (t = 0; t < nt; t++) {
      for (k = 0; k < 3; k++) {
        var v = I[3 * t + k], o = 9 * t + 3 * k, sx = 0, sy = 0, sz = 0, lst = inc[v] || [], g;
        for (var q = 0; q < lst.length; q++) {
          g = lst[q];
          if (fn[3 * t] * fn[3 * g] + fn[3 * t + 1] * fn[3 * g + 1] + fn[3 * t + 2] * fn[3 * g + 2] >= creaseCos) {
            sx += fw[3 * g]; sy += fw[3 * g + 1]; sz += fw[3 * g + 2];
          }
        }
        var nn = (sx || sy || sz) ? norm3(sx, sy, sz) : [fn[3 * t], fn[3 * t + 1], fn[3 * t + 2]];
        pos[o] = P[3 * v]; pos[o + 1] = P[3 * v + 1]; pos[o + 2] = P[3 * v + 2];
        nor[o] = nn[0]; nor[o + 1] = nn[1]; nor[o + 2] = nn[2];
      }
    }
    var seen = {}, lines = [];
    for (t = 0; t < nt; t++) {
      for (k = 0; k < 3; k++) {
        var e0 = I[3 * t + k], e1 = I[3 * t + (k + 1) % 3];
        var key = e0 < e1 ? e0 + '_' + e1 : e1 + '_' + e0;
        if (seen[key]) { continue; }
        seen[key] = 1;
        lines.push(P[3 * e0], P[3 * e0 + 1], P[3 * e0 + 2], P[3 * e1], P[3 * e1 + 1], P[3 * e1 + 2]);
      }
    }
    return { pos: pos, nor: nor, count: nt * 3, lines: new Float32Array(lines) };
  }

  function niceStep(size) {
    var raw = Math.max(size / 12, 1e-3), p = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), m = raw / p;
    return (m < 1.5 ? 1 : (m < 3.5 ? 2 : 5)) * p;
  }

  function mount(canvas, scene, options) {
    options = options || {};
    var api = { ok: false, error: null, dispose: function () {} };
    function fail(msg) {
      api.error = msg;
      if (typeof options.onError === 'function') { try { options.onError(msg); } catch (e) { /* yok say */ } }
      return api;
    }
    if (!canvas || !canvas.getContext) { return fail('Tuval (canvas) bulunamadı.'); }
    var gl = null;
    try {
      var attrs = { antialias: true, preserveDrawingBuffer: true, alpha: false };
      gl = canvas.getContext('webgl', attrs) || canvas.getContext('experimental-webgl', attrs);
    } catch (e) { gl = null; }
    if (!gl) { return fail('Bu tarayıcı WebGL desteklemiyor; 3B görüntüleyici açılamadı.'); }

    function compile(type, src) {
      var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { throw new Error(gl.getShaderInfoLog(s) || 'gölgelendirici hatası'); }
      return s;
    }
    function program(vs, fs) {
      var p = gl.createProgram(), a = compile(gl.VERTEX_SHADER, vs), b = compile(gl.FRAGMENT_SHADER, fs);
      gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p);
      gl.deleteShader(a); gl.deleteShader(b);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { throw new Error(gl.getProgramInfoLog(p) || 'bağlama hatası'); }
      return p;
    }
    var prog, lprog;
    try { prog = program(VS, FS); lprog = program(LVS, LFS); } catch (e) { return fail('WebGL başlatılamadı: ' + e.message); }
    var loc = {
      aPos: gl.getAttribLocation(prog, 'aPos'), aNor: gl.getAttribLocation(prog, 'aNor'),
      uMVP: gl.getUniformLocation(prog, 'uMVP'), uColor: gl.getUniformLocation(prog, 'uColor'),
      uEye: gl.getUniformLocation(prog, 'uEye'), uKey: gl.getUniformLocation(prog, 'uKey'),
      uFill: gl.getUniformLocation(prog, 'uFill'), uEmissive: gl.getUniformLocation(prog, 'uEmissive'),
      uSpec: gl.getUniformLocation(prog, 'uSpec')
    };
    var lloc = { aPos: gl.getAttribLocation(lprog, 'aPos'), uMVP: gl.getUniformLocation(lprog, 'uMVP'),
      uColor: gl.getUniformLocation(lprog, 'uColor') };

    var buffers = [], parts = [], creaseCos = Math.cos(38 * Math.PI / 180);
    function buf(data) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); buffers.push(b); return b; }
    var sc = scene || {}, list = sc.parts || [], i;
    for (i = 0; i < list.length; i++) {
      var bp = buildPart(list[i], creaseCos), col = list[i].color || [200, 200, 200], mat = list[i].material || 'mat';
      if (!bp.count) { continue; }
      parts.push({
        pos: buf(bp.pos), nor: buf(bp.nor), count: bp.count, lines: buf(bp.lines), lcount: bp.lines.length / 3,
        color: [col[0] / 255, col[1] / 255, col[2] / 255],
        emissive: mat === 'ışık' ? 0.85 : 0.0,
        spec: (mat === 'metal' || mat === 'parlak' || mat === 'cam') ? 0.45 : 0.06
      });
    }
    var bmin = (sc.bounds && sc.bounds.min) || [-1, -1, -1], bmax = (sc.bounds && sc.bounds.max) || [1, 1, 1];
    var center = [(bmin[0] + bmax[0]) / 2, (bmin[1] + bmax[1]) / 2, (bmin[2] + bmax[2]) / 2];
    var radius = Math.max(0.1, 0.5 * Math.sqrt(Math.pow(bmax[0] - bmin[0], 2) + Math.pow(bmax[1] - bmin[1], 2) + Math.pow(bmax[2] - bmin[2], 2)));
    var size = Math.max(bmax[0] - bmin[0], bmax[2] - bmin[2], 1e-3);
    var step = niceStep(size * 1.6), ext = Math.ceil(size * 1.0 / step) * step, g = [], x;
    for (x = -ext; x <= ext + 1e-9; x += step) {
      g.push(center[0] + x, bmin[1], center[2] - ext, center[0] + x, bmin[1], center[2] + ext);
      g.push(center[0] - ext, bmin[1], center[2] + x, center[0] + ext, bmin[1], center[2] + x);
    }
    var gridBuf = buf(new Float32Array(g)), gridCount = g.length / 3;

    var bg = options.background || [0.93, 0.945, 0.965];
    var dark = (bg[0] + bg[1] + bg[2]) / 3 < 0.5;
    var defaults = { yaw: 0.6, pitch: 0.42, dist: radius / Math.sin(20 * Math.PI / 180) * 1.05 };
    var cam = { yaw: defaults.yaw, pitch: defaults.pitch, dist: defaults.dist, tx: center[0], ty: center[1], tz: center[2] };
    var state = { auto: options.autoRotate !== false, wire: !!options.wireframe, grid: options.grid !== false,
      dirty: true, raf: 0, last: 0, disposed: false };
    var listeners = [];
    function on(el, ev, fn, opt) { el.addEventListener(ev, fn, opt || false); listeners.push([el, ev, fn, opt || false]); }

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var w = Math.max(1, Math.round((canvas.clientWidth || canvas.width || 300) * dpr));
      var h = Math.max(1, Math.round((canvas.clientHeight || canvas.height || 150) * dpr));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      state.dirty = true;
    }
    function eyePos() {
      var cp = Math.cos(cam.pitch);
      return [cam.tx + cam.dist * cp * Math.sin(cam.yaw), cam.ty + cam.dist * Math.sin(cam.pitch), cam.tz + cam.dist * cp * Math.cos(cam.yaw)];
    }
    function draw() {
      resize();
      var w = canvas.width, h = canvas.height;
      gl.viewport(0, 0, w, h);
      gl.clearColor(bg[0], bg[1], bg[2], 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      var e = eyePos(), t = [cam.tx, cam.ty, cam.tz];
      var proj = mat4Persp(40 * Math.PI / 180, w / h, Math.max(cam.dist * 0.01, 1e-3), cam.dist * 4 + radius * 6);
      var mvp = mat4Mul(proj, mat4LookAt(e, t, [0, 1, 0]));
      var f = norm3(t[0] - e[0], t[1] - e[1], t[2] - e[2]);
      var r = norm3(-f[2], 0, f[0]);
      var u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
      function lv(a, b, c) { return norm3(a * r[0] + b * u[0] - c * f[0], a * r[1] + b * u[1] - c * f[1], a * r[2] + b * u[2] - c * f[2]); }
      var key = lv(-0.55, 0.85, 0.6), fill = lv(0.8, 0.15, 0.25);
      if (state.grid) {
        gl.useProgram(lprog);
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.uniformMatrix4fv(lloc.uMVP, false, new Float32Array(mvp));
        gl.uniform4f(lloc.uColor, dark ? 1 : 0, dark ? 1 : 0, dark ? 1 : 0.1, dark ? 0.12 : 0.13);
        gl.bindBuffer(gl.ARRAY_BUFFER, gridBuf);
        gl.enableVertexAttribArray(lloc.aPos);
        gl.vertexAttribPointer(lloc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, gridCount);
        gl.disable(gl.BLEND);
      }
      gl.useProgram(prog);
      gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
      gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
      gl.uniformMatrix4fv(loc.uMVP, false, new Float32Array(mvp));
      gl.uniform3f(loc.uEye, e[0], e[1], e[2]);
      gl.uniform3f(loc.uKey, key[0], key[1], key[2]);
      gl.uniform3f(loc.uFill, fill[0], fill[1], fill[2]);
      gl.enableVertexAttribArray(loc.aPos);
      gl.enableVertexAttribArray(loc.aNor);
      for (var k = 0; k < parts.length; k++) {
        var p = parts[k];
        gl.uniform3f(loc.uColor, p.color[0], p.color[1], p.color[2]);
        gl.uniform1f(loc.uEmissive, p.emissive);
        gl.uniform1f(loc.uSpec, p.spec);
        gl.bindBuffer(gl.ARRAY_BUFFER, p.pos); gl.vertexAttribPointer(loc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, p.nor); gl.vertexAttribPointer(loc.aNor, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.TRIANGLES, 0, p.count);
      }
      gl.disableVertexAttribArray(loc.aNor);
      gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.disable(gl.CULL_FACE);
      if (state.wire) {
        gl.useProgram(lprog);
        gl.uniformMatrix4fv(lloc.uMVP, false, new Float32Array(mvp));
        gl.uniform4f(lloc.uColor, dark ? 0.9 : 0.08, dark ? 0.95 : 0.1, dark ? 1.0 : 0.16, 0.85);
        gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.enableVertexAttribArray(lloc.aPos);
        for (var j = 0; j < parts.length; j++) {
          gl.bindBuffer(gl.ARRAY_BUFFER, parts[j].lines);
          gl.vertexAttribPointer(lloc.aPos, 3, gl.FLOAT, false, 0, 0);
          gl.drawArrays(gl.LINES, 0, parts[j].lcount);
        }
        gl.disable(gl.BLEND);
      }
      state.dirty = false;
    }
    function frame(ts) {
      if (state.disposed) { return; }
      var dt = state.last ? Math.min(0.1, (ts - state.last) / 1000) : 0;
      state.last = ts;
      if (state.auto && !drag.active) { cam.yaw += dt * 0.5; state.dirty = true; }
      if (state.dirty) { draw(); }
      state.raf = window.requestAnimationFrame(frame);
    }
    function clampPitch() { cam.pitch = Math.max(-1.45, Math.min(1.45, cam.pitch)); }
    function zoom(f) { cam.dist = Math.max(radius * 0.15, Math.min(radius * 40, cam.dist * f)); state.dirty = true; }
    function pan(dx, dy) {
      var s = cam.dist * 0.0018;
      var e = eyePos(), f = norm3(cam.tx - e[0], cam.ty - e[1], cam.tz - e[2]);
      var r = norm3(-f[2], 0, f[0]);
      var u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
      cam.tx += (-dx * r[0] + dy * u[0]) * s; cam.ty += (-dx * r[1] + dy * u[1]) * s; cam.tz += (-dx * r[2] + dy * u[2]) * s;
      state.dirty = true;
    }
    var drag = { active: false, mode: 'rotate', x: 0, y: 0, pts: {}, pinch: 0, mid: null };
    function ptCount() { var n = 0, k; for (k in drag.pts) { if (Object.prototype.hasOwnProperty.call(drag.pts, k)) { n++; } } return n; }
    function twoPts() { var a = [], k; for (k in drag.pts) { if (Object.prototype.hasOwnProperty.call(drag.pts, k)) { a.push(drag.pts[k]); } } return a; }
    on(canvas, 'pointerdown', function (ev) {
      drag.pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      if (canvas.setPointerCapture) { try { canvas.setPointerCapture(ev.pointerId); } catch (e) { /* yok say */ } }
      drag.active = true;
      drag.mode = (ev.button === 2 || ev.shiftKey || ev.ctrlKey) ? 'pan' : 'rotate';
      drag.x = ev.clientX; drag.y = ev.clientY;
      if (ptCount() === 2) {
        var a = twoPts();
        drag.pinch = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
        drag.mid = [(a[0].x + a[1].x) / 2, (a[0].y + a[1].y) / 2];
      }
      if (canvas.focus) { try { canvas.focus({ preventScroll: true }); } catch (e) { canvas.focus(); } }
      ev.preventDefault();
    });
    on(canvas, 'pointermove', function (ev) {
      if (!drag.pts[ev.pointerId]) { return; }
      drag.pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      if (ptCount() >= 2) {
        var a = twoPts(), d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y), m = [(a[0].x + a[1].x) / 2, (a[0].y + a[1].y) / 2];
        if (drag.pinch > 0 && d > 0) { zoom(drag.pinch / d); }
        if (drag.mid) { pan(m[0] - drag.mid[0], m[1] - drag.mid[1]); }
        drag.pinch = d; drag.mid = m;
        return;
      }
      var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
      drag.x = ev.clientX; drag.y = ev.clientY;
      if (drag.mode === 'pan') { pan(dx, dy); } else { cam.yaw -= dx * 0.008; cam.pitch += dy * 0.008; clampPitch(); state.dirty = true; }
    });
    function up(ev) {
      delete drag.pts[ev.pointerId];
      if (ptCount() === 0) { drag.active = false; drag.pinch = 0; drag.mid = null; }
      else if (ptCount() === 1) { var a = twoPts(); drag.x = a[0].x; drag.y = a[0].y; drag.pinch = 0; drag.mid = null; }
    }
    on(canvas, 'pointerup', up);
    on(canvas, 'pointercancel', up);
    on(canvas, 'wheel', function (ev) { ev.preventDefault(); zoom(ev.deltaY > 0 ? 1.12 : 1 / 1.12); }, { passive: false });
    on(canvas, 'contextmenu', function (ev) { ev.preventDefault(); });
    on(canvas, 'keydown', function (ev) {
      var k = ev.key, used = true;
      if (k === 'ArrowLeft') { if (ev.shiftKey) { pan(20, 0); } else { cam.yaw += 0.12; } }
      else if (k === 'ArrowRight') { if (ev.shiftKey) { pan(-20, 0); } else { cam.yaw -= 0.12; } }
      else if (k === 'ArrowUp') { if (ev.shiftKey) { pan(0, 20); } else { cam.pitch += 0.1; clampPitch(); } }
      else if (k === 'ArrowDown') { if (ev.shiftKey) { pan(0, -20); } else { cam.pitch -= 0.1; clampPitch(); } }
      else if (k === '+' || k === '=') { zoom(1 / 1.15); }
      else if (k === '-' || k === '_') { zoom(1.15); }
      else if (k === 'r' || k === 'R') { api.resetView(); }
      else if (k === 'a' || k === 'A') { api.toggleAutoRotate(); }
      else if (k === 'w' || k === 'W' || k === 't' || k === 'T') { api.toggleWireframe(); }
      else { used = false; }
      if (used) { state.dirty = true; ev.preventDefault(); }
    });
    if (window.ResizeObserver) {
      var ro = new window.ResizeObserver(function () { state.dirty = true; });
      ro.observe(canvas);
      listeners.push([null, 'ro', ro, false]);
    } else {
      on(window, 'resize', function () { state.dirty = true; });
    }
    if (canvas.getAttribute && !canvas.getAttribute('tabindex')) { canvas.setAttribute('tabindex', '0'); }

    api.ok = true;
    api.version = 1;
    api.info = { title: sc.title || '', triangles: sc.triangles || 0, parts: list.length, bounds: { min: bmin, max: bmax } };
    api.resetView = function () { cam.yaw = defaults.yaw; cam.pitch = defaults.pitch; cam.dist = defaults.dist; cam.tx = center[0]; cam.ty = center[1]; cam.tz = center[2]; state.dirty = true; };
    api.setAutoRotate = function (b) { state.auto = !!b; state.dirty = true; if (typeof options.onChange === 'function') { options.onChange(api.state()); } return state.auto; };
    api.toggleAutoRotate = function () { return api.setAutoRotate(!state.auto); };
    api.setWireframe = function (b) { state.wire = !!b; state.dirty = true; if (typeof options.onChange === 'function') { options.onChange(api.state()); } return state.wire; };
    api.toggleWireframe = function () { return api.setWireframe(!state.wire); };
    api.setGrid = function (b) { state.grid = !!b; state.dirty = true; return state.grid; };
    api.state = function () { return { autoRotate: state.auto, wireframe: state.wire, grid: state.grid }; };
    api.screenshot = function () { draw(); return canvas.toDataURL('image/png'); };
    api.downloadPNG = function (name) {
      var a = document.createElement('a');
      a.href = api.screenshot(); a.download = name || 'nexus-3d.png';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
    };
    api.dispose = function () {
      if (state.disposed) { return; }
      state.disposed = true;
      if (state.raf) { window.cancelAnimationFrame(state.raf); }
      for (var q = 0; q < listeners.length; q++) {
        var L = listeners[q];
        if (L[1] === 'ro') { L[2].disconnect(); } else { L[0].removeEventListener(L[1], L[2], L[3]); }
      }
      listeners = [];
      for (var b = 0; b < buffers.length; b++) { gl.deleteBuffer(buffers[b]); }
      buffers = []; parts = [];
      gl.deleteProgram(prog); gl.deleteProgram(lprog);
    };
    resize();
    state.raf = window.requestAnimationFrame(frame);
    return api;
  }

  window.NexusViewer = { version: 1, mount: mount };
})();
"""

_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="nexus-3d">
<title>__TITLE__ · nexus-3d</title>
<style>
:root { color-scheme: dark; --bg: #14161c; --panel: #1d2029; --line: #2c3140; --text: #e9ecf3; --muted: #9aa3b5; --accent: #6ea8ff; }
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; background: var(--bg); color: var(--text);
  font: 15px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif; }
.app { display: grid; grid-template-columns: 1fr 300px; grid-template-rows: auto 1fr; height: 100%; }
header { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
  padding: 10px 16px; border-bottom: 1px solid var(--line); background: var(--panel); }
h1 { font-size: 17px; margin: 0; font-weight: 650; }
h1 small { color: var(--muted); font-weight: 500; margin-left: 6px; }
.tools { display: flex; flex-wrap: wrap; gap: 8px; }
button { font: inherit; color: var(--text); background: #262b38; border: 1px solid var(--line); border-radius: 9px;
  padding: 7px 12px; cursor: pointer; }
button:hover { background: #2f3546; }
button[aria-pressed="true"] { background: #23406e; border-color: var(--accent); }
button:focus-visible, canvas:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
.stage { position: relative; min-height: 240px; }
canvas { display: block; width: 100%; height: 100%; touch-action: none; background: #20232c; }
.hint { position: absolute; left: 12px; bottom: 10px; color: var(--muted); font-size: 12.5px; background: rgba(20,22,28,.75);
  padding: 5px 9px; border-radius: 8px; pointer-events: none; }
.msg { position: absolute; inset: 0; display: none; align-items: center; justify-content: center; padding: 24px; text-align: center; color: var(--text); }
aside { border-left: 1px solid var(--line); background: var(--panel); padding: 14px 16px; overflow: auto; }
aside h2 { font-size: 14px; margin: 14px 0 6px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 4px 10px; }
dt { color: var(--muted); }
dd { margin: 0; }
ul { list-style: none; margin: 0; padding: 0; }
li { display: flex; align-items: center; gap: 8px; padding: 3px 0; }
.sw { width: 14px; height: 14px; border-radius: 4px; border: 1px solid rgba(255,255,255,.25); flex: none; }
footer { color: var(--muted); font-size: 12px; margin-top: 16px; }
@media (max-width: 760px) { .app { grid-template-columns: 1fr; grid-template-rows: auto 62vh auto; } aside { border-left: 0; border-top: 1px solid var(--line); } }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
</head>
<body>
<div class="app">
  <header>
    <h1>__TITLE__<small>nexus-3d</small></h1>
    <div class="tools" role="toolbar" aria-label="Görüntüleyici araçları">
      <button type="button" id="btn-auto" aria-pressed="true">Otomatik döndür</button>
      <button type="button" id="btn-wire" aria-pressed="false">Tel kafes</button>
      <button type="button" id="btn-grid" aria-pressed="true">Izgara</button>
      <button type="button" id="btn-reset">Görünümü sıfırla</button>
      <button type="button" id="btn-png">PNG indir</button>
    </div>
  </header>
  <main class="stage">
    <canvas id="view" tabindex="0" aria-label="3B model görüntüleyici: sürükleyerek döndürün, tekerlekle yakınlaştırın"></canvas>
    <div class="msg" id="msg" role="alert"></div>
    <div class="hint">Sürükle: döndür · Sağ tık / Shift / iki parmak: kaydır · Tekerlek / çimdik: yakınlaştır · Klavye: oklar, + −, R, A, W</div>
  </main>
  <aside aria-label="Model bilgisi">
    <h2>Model</h2>
    <dl>
      <dt>Ad</dt><dd id="i-title"></dd>
      <dt>Üçgen</dt><dd id="i-tris"></dd>
      <dt>Parça</dt><dd id="i-parts"></dd>
      <dt>Boyut</dt><dd id="i-size"></dd>
    </dl>
    <h2>Parçalar</h2>
    <ul id="i-list"></ul>
    <footer>nexus-3d ile oluşturuldu · kural tabanlı (prosedürel) model · 1 birim = 1 cm</footer>
  </aside>
</div>
<script type="application/json" id="nexus-scene">__JSON__</script>
<script>
__JS__
</script>
<script>
(function () {
  'use strict';
  var scene = JSON.parse(document.getElementById('nexus-scene').textContent);
  function fmt(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); }
  function dec(n) { return (Math.round(n * 10) / 10).toString().replace('.', ','); }
  var b = scene.bounds || { min: [0, 0, 0], max: [0, 0, 0] };
  document.getElementById('i-title').textContent = scene.title || '';
  document.getElementById('i-tris').textContent = fmt(scene.triangles || 0);
  document.getElementById('i-parts').textContent = fmt((scene.parts || []).length);
  document.getElementById('i-size').textContent = dec(b.max[0] - b.min[0]) + ' × ' + dec(b.max[1] - b.min[1]) + ' × ' + dec(b.max[2] - b.min[2]) + ' birim';
  var ul = document.getElementById('i-list');
  (scene.parts || []).forEach(function (p) {
    var li = document.createElement('li'), sw = document.createElement('span'), t = document.createElement('span');
    sw.className = 'sw';
    sw.style.background = 'rgb(' + p.color[0] + ',' + p.color[1] + ',' + p.color[2] + ')';
    t.textContent = p.name;
    li.appendChild(sw); li.appendChild(t); ul.appendChild(li);
  });
  var msg = document.getElementById('msg');
  var v = window.NexusViewer.mount(document.getElementById('view'), scene, {
    autoRotate: !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches),
    background: [0.125, 0.137, 0.173],
    onError: function (m) { msg.textContent = m + ' PNG önizleme dosyasına bakabilir ya da OBJ/glTF dosyasını Blender ile açabilirsiniz.'; msg.style.display = 'flex'; }
  });
  function sync() {
    if (!v.ok) { return; }
    var s = v.state();
    document.getElementById('btn-auto').setAttribute('aria-pressed', String(s.autoRotate));
    document.getElementById('btn-wire').setAttribute('aria-pressed', String(s.wireframe));
    document.getElementById('btn-grid').setAttribute('aria-pressed', String(s.grid));
  }
  if (v.ok) { sync(); }
  document.getElementById('btn-auto').addEventListener('click', function () { if (v.ok) { v.toggleAutoRotate(); sync(); } });
  document.getElementById('btn-wire').addEventListener('click', function () { if (v.ok) { v.toggleWireframe(); sync(); } });
  document.getElementById('btn-grid').addEventListener('click', function () { if (v.ok) { v.setGrid(!v.state().grid); sync(); } });
  document.getElementById('btn-reset').addEventListener('click', function () { if (v.ok) { v.resetView(); } });
  document.getElementById('btn-png').addEventListener('click', function () { if (v.ok) { v.downloadPNG(__FILE__); } });
  document.getElementById('view').addEventListener('keydown', function () { setTimeout(sync, 0); });
})();
</script>
</body>
</html>
"""


def viewer_js() -> str:
    """Yeniden kullanılabilir WebGL görüntüleyici betiği (window.NexusViewer)."""
    return _JS.strip() + "\n"


def _json_for_script(data: Dict[str, Any]) -> str:
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def viewer_html(scene: Scene) -> str:
    """Kendi başına çalışan HTML görüntüleyici sayfası."""
    from .exporters import scene_json
    from ..paths import slugify
    data = scene_json(scene)
    title = html.escape(scene.title or "3B sahne")
    fname = json.dumps(slugify(scene.title or "nexus-3d", default="nexus-3d") + ".png")
    repl = {"TITLE": title, "FILE": fname, "JS": viewer_js(), "JSON": _json_for_script(data)}
    return re.sub(r"__(TITLE|FILE|JSON|JS)__", lambda m: repl[m.group(1)], _PAGE)
