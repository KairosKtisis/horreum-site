/* Horreum hero Atlas: one quad, one fragment shader, three textures. No library. */
(function () {
  var hero = document.querySelector('.hero');
  var stage = document.querySelector('.atlas');
  var canvas = document.getElementById('atlas-canvas');
  var label = document.getElementById('atlas-label');
  if (!canvas || !stage) return;

  var RAD = Math.PI / 180;
  var DISC = 0.84;                       // disc radius as a share of half the canvas
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Tour stops: [name, lat, lon, bottle line, neighbours [lat, lon]...]
  var STOPS = [
    ['Champagne', 49.05, 4.0, 'Brut Rosé, Locker 7', [[49.9, 6.9], [47.0, 4.8]]],
    ['Tuscany', 43.4, 11.2, 'Brunello, Locker 3', [[44.7, 8.0], [44.1, 4.8]]],
    ['Rioja', 42.4, -2.5, 'Gran Reserva, Locker 12', [[41.1, -7.7], [44.8, -0.6]]],
    ['Stellenbosch', -33.9, 18.9, 'Chenin Blanc, Locker 5', []],
    ['Barossa Valley', -34.5, 138.9, 'Shiraz, Locker 9', [[-33.9, 115.1]]],
    ['Marlborough', -41.5, 173.9, 'Sauvignon Blanc, Locker 3', [[-39.5, 176.8]]],
    ['Mendoza', -33.0, -68.8, 'Malbec, Locker 14', [[-33.7, -70.9]]],
    ['Napa Valley', 38.5, -122.3, 'Cabernet Sauvignon, Locker 1', [[38.4, -122.9], [45.2, -123.1]]]
  ];
  function vec(lat, lon) {
    var a = lat * RAD, o = lon * RAD;
    return [Math.cos(a) * Math.sin(o), Math.sin(a), Math.cos(a) * Math.cos(o)];
  }
  var pins = [];                          // {v, stop, lit, at}
  STOPS.forEach(function (s, i) {
    pins.push({ v: vec(s[1], s[2]), stop: i, main: true, lit: 0, at: -1 });
    s[4].forEach(function (n, k) { pins.push({ v: vec(n[0], n[1]), stop: i, main: false, lit: 0, at: -1, lag: 0.35 + k * 0.3 }); });
  });
  var NP = 20;

  var gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) { stage.classList.add('no-gl'); return; }

  var VS = 'attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}';
  var FS = [
    'precision highp float;',
    'varying vec2 p;',
    'uniform mat3 uM;uniform vec3 uSun;uniform float uR,uT,uPx;',
    'uniform sampler2D uDay,uNight,uCloud;',
    'uniform vec4 uPin[' + NP + '];',
    'void main(){',
    ' vec2 q=p/uR;float r2=dot(q,q);float r=sqrt(r2);',
    ' vec3 col=vec3(0.);float a=0.;',
    ' float side=dot(normalize(q+1e-5),normalize(uSun.xy));',
    ' if(r<1.){',
    '  vec3 nv=vec3(q,sqrt(1.-r2));vec3 nw=uM*nv;',
    '  float lon=atan(nw.x,nw.z),lat=asin(clamp(nw.y,-1.,1.));',
    '  vec2 uv=vec2(lon/6.2831853+.5,.5-lat/3.14159265);',
    '  vec3 day=texture2D(uDay,uv).rgb;',
    '  float cl=texture2D(uCloud,vec2(uv.x+uT*.0006,uv.y)).r;',
    '  float nl=texture2D(uNight,uv).r;',
    '  float d=dot(nv,uSun);',
    '  float lit=smoothstep(-.10,.32,d);',
    '  vec3 dc=day*day*1.35+day*.25;',                       // deepen oceans, keep land
    '  dc=mix(dc,vec3(1.),smoothstep(.25,.95,cl)*.92);',
    '  dc*=.18+1.05*max(d,0.);',
    '  vec3 nc=(day*vec3(.050,.066,.115)+vec3(.004,.006,.012))*(1.-cl*.4);',        // moonlit land, barely
    '  nc+=vec3(1.,.74,.40)*pow(nl,1.35)*1.7;',              // city lights, the app\'s gold
    '  col=mix(nc,dc,lit);',
    '  float f=pow(1.-nv.z,3.2);',
    '  col+=vec3(.30,.56,1.)*f*(.10+1.15*smoothstep(-.35,.5,d));',
    '  vec3 warm=vec3(1.,.55,.25)*smoothstep(-.2,.05,d)*(1.-smoothstep(.05,.3,d));',
    '  col+=warm*.05*(1.-f);',                               // dusk band
    '  float g=0.;',
    '  for(int i=0;i<' + NP + ';i++){',
    '   float w=uPin[i].w;if(w>.001){float dd=1.-dot(nw,uPin[i].xyz);',
    '   g+=w*(exp(-dd*uPx)+.24*exp(-dd*uPx*.07)+.035*exp(-dd*uPx*.012));}',
    '  }',
    '  col+=vec3(1.,.80,.48)*g+vec3(1.)*max(g-1.,0.)*.35;',
    '  a=smoothstep(1.,.996,r);',
    '  col*=a;',
    ' }',
    ' float h=exp(-max(r-1.,0.)*26.)*(.05+.60*smoothstep(-.45,.65,side));',
    ' if(r>=.996){vec3 hc=vec3(.28,.52,1.)*h;col+=hc*(1.-a);a=a+(1.-a)*min(h*1.1,1.);}',
    ' gl_FragColor=vec4(col,a);',
    '}'
  ].join('\n');

  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { console.error(gl.getShaderInfoLog(o)); } return o; }
  var prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { stage.classList.add('no-gl'); return; }
  gl.useProgram(prog);
  var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  var la = gl.getAttribLocation(prog, 'a'); gl.enableVertexAttribArray(la); gl.vertexAttribPointer(la, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['uM', 'uSun', 'uR', 'uT', 'uPx', 'uDay', 'uNight', 'uCloud', 'uPin'].forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });
  gl.disable(gl.DEPTH_TEST);

  var TEX = {};
  function tex(unit, src, done) {
    var t = gl.createTexture(), im = new Image();
    TEX[unit] = t;
    im.onload = function () {
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      done();
    };
    im.onerror = function () { stage.classList.add('no-gl'); };
    im.src = src;
  }
  var pending = 3, ready = false;
  function one() { if (--pending === 0) { ready = true; start(); window.setTimeout(sharpen, 700); } }

  /* First paint uses light textures (2048 day, 1024 clouds). Once the globe is up, a 4096 day map and 2048 clouds
     are fetched and decoded off the main thread, then swapped in, so coastlines hold at phone pixel density.
     Skipped on Save-Data or 2G connections, on small canvases, and where the GPU can't take a 4096 texture. */
  function sharpen() {
    try {
      var c = navigator.connection;
      if (c && (c.saveData || /(^|-)2g$/.test(c.effectiveType || ''))) return;
      if (W < 900 || gl.getParameter(gl.MAX_TEXTURE_SIZE) < 4096 || !window.createImageBitmap || !window.fetch) return;
      swap(0, '/assets/img/earth-day-4k.webp', function () { swap(2, '/assets/img/earth-clouds-2k.webp'); });
    } catch (e) {}
  }
  function swap(unit, src, then) {
    fetch(src).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { return createImageBitmap(b); }).then(function (bm) {
      if (gl.isContextLost()) return;
      var t = gl.createTexture();
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bm);
      if (TEX[unit]) gl.deleteTexture(TEX[unit]); TEX[unit] = t;
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      if (bm.close) bm.close();
      stage.setAttribute('data-sharp', String(unit));
      kick();                                               // a held (reduced-motion) globe redraws once
      if (then) then();
    }).catch(function () {});                               // the lighter texture simply stays
  }
  tex(0, '/assets/img/earth-day.webp', one);
  tex(1, '/assets/img/earth-night.webp', one);
  tex(2, '/assets/img/earth-clouds.webp', one);
  gl.uniform1i(U.uDay, 0); gl.uniform1i(U.uNight, 1); gl.uniform1i(U.uCloud, 2);

  // ── camera ──────────────────────────────────────────────────────────────
  var W = 0, H = 0, cssS = 0, focal = [0, 0], sun = [0, 0, 1];
  function layout() {
    var r = canvas.getBoundingClientRect();
    cssS = r.width;
    var dpr = Math.min(window.devicePixelRatio || 1, cssS > 800 ? 1.5 : 2);
    var px = Math.round(cssS * dpr);
    if (px !== W) { W = H = px; canvas.width = canvas.height = px; gl.viewport(0, 0, px, px); }
    var cs = getComputedStyle(stage);
    focal = [parseFloat(cs.getPropertyValue('--fx')) || 0, parseFloat(cs.getPropertyValue('--fy')) || 0];
    var sx = parseFloat(cs.getPropertyValue('--sx')), sy = parseFloat(cs.getPropertyValue('--sy')), sz = parseFloat(cs.getPropertyValue('--sz'));
    var l = Math.hypot(sx, sy, sz) || 1; sun = [sx / l, sy / l, sz / l];
  }
  function mul(A, B) { var C = [], i, j; for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) C[i * 3 + j] = A[i * 3] * B[j] + A[i * 3 + 1] * B[3 + j] + A[i * 3 + 2] * B[6 + j]; return C; }
  function rx(a) { var c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, c, -s, 0, s, c]; }
  function ry(b) { var c = Math.cos(b), s = Math.sin(b); return [c, 0, s, 0, 1, 0, -s, 0, c]; }
  function view(lat, lon) {
    var a = -Math.asin(focal[1]), b = Math.asin(Math.max(-1, Math.min(1, focal[0] / Math.cos(a))));
    return mul(mul(ry(b), rx(a)), mul(rx(lat * RAD), ry(-lon * RAD)));
  }
  function apply(V, v) { return [V[0] * v[0] + V[1] * v[1] + V[2] * v[2], V[3] * v[0] + V[4] * v[1] + V[5] * v[2], V[6] * v[0] + V[7] * v[1] + V[8] * v[2]]; }

  var TILT = 0.62, HOLD = 6.2;
  var cam = { lat: STOPS[0][1] * TILT, lon: STOPS[0][2] + 34 };
  var tgt = { lat: STOPS[0][1] * TILT, lon: STOPS[0][2] };
  var cur = 0, stopAt = 0, shown = -1, clock = 0, last = 0, running = false, visible = true;
  var pinData = new Float32Array(NP * 4);

  function setLabel(i) {
    if (shown === i) return; shown = i;
    label.classList.remove('on');
    if (i < 0) return;
    window.setTimeout(function () {
      if (shown !== i) return;
      label.querySelector('.atlas-place').textContent = STOPS[i][0];
      label.querySelector('.atlas-bottle').textContent = STOPS[i][3];
      label.classList.remove('ping'); void label.offsetWidth; label.classList.add('on', 'ping');
    }, reduce ? 0 : 260);
  }

  function frame(now) {
    if (!running) return;
    var dt = Math.min((now - last) / 1000, 0.05); last = now; clock += dt;
    var since = clock - stopAt;
    if (!reduce) {
      if (since > HOLD) {
        cur = (cur + 1) % STOPS.length; stopAt = clock; since = 0;
        var nl = STOPS[cur][2]; while (nl - tgt.lon > 180) nl -= 360; while (nl - tgt.lon < -180) nl += 360;
        tgt.lat = STOPS[cur][1] * TILT; tgt.lon = nl; setLabel(-1);
      }
      tgt.lon -= dt * 0.9;                                  // the planet keeps turning under a hold
      var k = 1 - Math.exp(-dt * 1.25);
      cam.lat += (tgt.lat - cam.lat) * k; cam.lon += (tgt.lon - cam.lon) * k;
    }
    var V = view(cam.lat, cam.lon);
    var arrived = Math.abs(cam.lon - tgt.lon) < 14 && Math.abs(cam.lat - tgt.lat) < 9;
    for (var i = 0; i < pins.length; i++) {
      var p = pins[i];
      if (reduce) { p.lit = p.main ? 0.8 : 0.42; }
      else {
        if (p.at < 0 && p.stop === cur && arrived) p.at = clock + (p.main ? 0 : p.lag);
        if (p.at >= 0 && clock >= p.at) {
          var age = clock - p.at;                             // flare, then settle
          var settle = p.main ? (p.stop === cur ? 1 : 0.55) : 0.42;
          var goal = settle + (age < 0.9 ? 0.9 * (1 - age / 0.9) : 0);
          p.lit += (goal - p.lit) * (1 - Math.exp(-dt * 7));
        }
      }
      pinData[i * 4] = p.v[0]; pinData[i * 4 + 1] = p.v[1]; pinData[i * 4 + 2] = p.v[2]; pinData[i * 4 + 3] = p.lit * (p.main ? 1 : 0.8);
    }
    if (arrived || reduce) setLabel(cur);
    // label follows its pin
    var m = apply(V, vec(STOPS[cur][1], STOPS[cur][2]));
    var R = cssS * 0.5 * DISC;
    var lx = cssS / 2 + m[0] * R, ly = cssS / 2 - m[1] * R;
    label.style.transform = 'translate3d(' + lx.toFixed(1) + 'px,' + ly.toFixed(1) + 'px,0)';
    label.classList.toggle('behind', m[2] < 0.15);
    var cr = canvas.getBoundingClientRect();
    label.classList.toggle('flip', cr.left + lx > window.innerWidth - 190);

    gl.uniformMatrix3fv(U.uM, false, new Float32Array(V));   // row-major V read column-major = V transposed
    gl.uniform3f(U.uSun, sun[0], sun[1], sun[2]);
    gl.uniform1f(U.uR, DISC); gl.uniform1f(U.uT, clock);
    var pinPx = 5.2 / R;                                      // core radius in radians for ~5 css px
    gl.uniform1f(U.uPx, 1 / (pinPx * pinPx));
    gl.uniform4fv(U.uPin, pinData);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (!stage.classList.contains('live')) stage.classList.add('live');
    if (reduce) { running = false; return; }
    requestAnimationFrame(frame);
  }
  function kick() {
    if (!ready || running || !visible || document.hidden) return;
    running = true; last = performance.now(); requestAnimationFrame(frame);
  }
  function start() {
    layout();
    if (reduce) { cam.lat = 26; cam.lon = 6; tgt.lat = cam.lat; tgt.lon = cam.lon; }
    kick();
  }
  window.addEventListener('resize', function () { layout(); if (reduce) kick(); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) running = false; else kick(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; if (!visible) running = false; else kick(); }, { threshold: 0.02 }).observe(hero);
  }
  // test hook: jump the clock so captures can show a settled stop
  window.__atlas = { stops: STOPS.length };
})();
