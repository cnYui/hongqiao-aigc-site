/* 参赛 / 获奖作品页的背景：一条横贯屏幕的「归途长线」，像简笔画一样一笔一笔画出来。
   景物是 Gemini 画的白描，去底后转成笔画数据（js/lineart.js，由 tools/build_lineart.py 生成），这里只负责摆放和落笔。
   卡片两排之间各有一幕：远山、江船、拱桥、列车、归人、村落、团圆桌，页尾连成一整幅。
   景物只放在上下两排卡片之间、不超出卡片的左右边，屏幕两侧只有一条线穿过；页尾才一字排满整屏。
   每幅景物 320 宽：y=0 是地平线，往上是负数。颜色和粗细在 css/scenery.css。 */
(function () {
  var main = document.querySelector("main"), art = window.LINEART;
  if (!main || !art) return;
  var GAP = (window.devicePixelRatio || 1) >= 2 ? 1 : 1.25;   // 两条线至少隔几个像素
  var DRAW = 2.6;                                      // 一幅景物从第一笔到最后一笔用几秒

  function plot(f, x0, x1, step) {
    var o = [], x;
    for (x = x0; x < x1; x += step) o.push([x, f(x)]);
    o.push([x1, f(x1)]);
    return o;
  }
  /* 笔画数据第一次用到时再解开 */
  function strokes(name) {
    var a = art[name];
    return a.list || (a.list = a.s.map(function (t) {
      var v = t.slice(2).match(/-?\d+/g), x = 0, y = 0, p = [], n = 0, i;
      for (i = 0; i < v.length; i += 2) { x += +v[i]; y += +v[i + 1]; p.push([x / 10, y / 10]); if (i) n += Math.hypot(+v[i], +v[i + 1]) / 10; }
      return { c: t.charAt(0), room: parseInt(t.charAt(1), 36) * .15, p: p, n: n };
    }));
  }

  var SIZE = .52;                                      // 平板和电脑上，卡片之间的景物最大缩放（1 = 320 像素宽）

  /* 景物按这个顺序一路排下去（山水、小吃、交通、城市交替，相邻的不重样）；"cloud" 是天上的云和鹤。
     手机上按顺序两两配成一幕，电脑上排在卡片之间。 */
  var chain = ["hills", "snack", "bridge", "bus", "sakura", "pullnoodle", "temple", "moto", "buffalo", "hotpot",
    "express", "shanghai", "lion", "lotus", "walker", "xian", "fishing", "cloud", "dumpling", "airport",
    "lanternfair", "panda", "station", "chongqing", "mooncake", "sunrise", "watertown", "candy", "tunnel", "maple",
    "village", "dragon", "xiaolong", "boat", "teastall", "pine", "festival", "doorway", "table"];
  /* 每个页面从不同的地方开始排，免得“参赛作品”和“获奖作品”开头一样 */
  var off = 0, nm = location.pathname.split("/").pop() || "index";
  for (var c = 0; c < nm.length; c++) off = (off * 31 + nm.charCodeAt(c)) % 997;
  var flat = chain.filter(function (n) { return n !== "cloud"; });
  var pairs = function (n) {
    var L = flat[(2 * n + off) % flat.length], R = flat[(2 * n + 1 + off) % flat.length];
    return [L, R, L === "express" || R === "express" ? "rail" : L === "boat" || R === "boat" || L === "bridge" || R === "bridge" ? "water" : "land"];
  };
  /* 页尾那一整排：四组主题，各页轮着用 */
  var ENDS = [
    ["hills", "boat", "bridge", "express", "tunnel", "walker", "village", "table"],
    ["sakura", "buffalo", "lotus", "fishing", "maple", "panda", "pine", "watertown"],
    ["shanghai", "snack", "temple", "hotpot", "xian", "pullnoodle", "chongqing", "mooncake"],
    ["lion", "bus", "dragon", "station", "lanternfair", "moto", "doorway", "airport"]
  ];

  /* ---------- 摆放 ---------- */
  function add(b, c, p, t0, dur) {
    var at = [0], i;
    for (i = 1; i < p.length; i++) at.push(at[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    b.list.push({ c: c, p: p, at: at, n: at[at.length - 1], t0: t0, dur: dur });
  }
  function feature(b, name, s, x, y, W, flip) {
    /* 缩小后挤在一起的细节不画 */
    var all = strokes(name).filter(function (k) { return k.n * s > 2 && k.room * s >= (k.c === "r" ? GAP * .62 : GAP); }), sum = 0, run = 0, start = .1 + x / W * .9;
    if (flip) all = all.slice().reverse();
    all.forEach(function (k) { sum += k.n + 6; });
    all.forEach(function (k) {
      var dur = Math.min(1.1, .16 + k.n / 260);
      add(b, k.c, k.p.map(function (q) { return [x + (flip ? 320 - q[0] : q[0]) * s, y + q[1] * s]; }), start + run / sum * (DRAW - .6), dur);
      run += k.n + 6;
    });
  }
  /* 两处景物之间的线：两头落在地平线上，中间微微起伏，不画成一条直线 */
  function link(b, kind, x0, x1, y, amp, W, s) {
    if (x1 - x0 < 4) return;
    var n = x1 - x0, step = Math.max(4, n / 90), t = .1 + Math.max(0, x0) / W * .9, dur = Math.max(.3, n / W * 2.4);
    var bump = function (x) { return Math.sin((x - x0) / n * Math.PI); };
    var f = kind === "rail" ? function (x) { return y - bump(x) * amp; } : function (x) { return y + bump(x) * Math.sin((x - x0) / Math.max(n / 2.2, 120) * 6.283) * amp * .7; };
    add(b, "a", plot(f, x0, x1, step), t, dur);
    if (kind === "rail") add(b, "b", plot(function (x) { return f(x) + 5.6 * s; }, x0, x1, step), t, dur);
    if (kind === "water" && n > 60) {
      add(b, "b", plot(function (x) { return f(x) + 9 + Math.sin(x / 9) * 1.4; }, x0 + n * .08, x0 + n * .42, 2), t + .3, dur * .5);
      add(b, "b", plot(function (x) { return f(x) + 11 + Math.sin(x / 9) * 1.4; }, x0 + n * .55, x0 + n * .93, 2), t + .6, dur * .5);
    }
  }

  /* ---------- 落笔 ---------- */
  var layer = document.createElement("div"), seen = {}, bands = [], io = null, queued = 0, last = "", pen = {}, still = matchMedia("(prefers-reduced-motion:reduce)").matches;
  layer.className = "scenery"; main.classList.add("has-scenery"); layer.setAttribute("aria-hidden", "true");
  main.insertBefore(layer, main.firstChild);
  ["a", "b", "r"].forEach(function (c) {
    var cs = getComputedStyle(layer);
    pen[c] = { color: cs.getPropertyValue("--pen-" + c).trim(), w: parseFloat(cs.getPropertyValue("--pen-" + c + "-w")) };
  });

  function sheet(b) {
    var e = document.createElement("canvas");
    e.style.cssText = "top:" + b.top + "px;width:" + b.W + "px;height:" + b.h + "px";
    e.width = e.height = 1;
    return e;
  }
  function open(b, e) {
    var d = Math.min(3, Math.max(1, window.devicePixelRatio || 1)), g;
    e.width = Math.round(b.W * d); e.height = Math.round(b.h * d);
    g = e.getContext("2d"); g.scale(e.width / b.W, e.height / b.h); g.lineCap = g.lineJoin = "round";
    return g;
  }
  function band(key, W, top, h, s) {
    var b = { key: key, W: W, top: top, h: h, list: [], raf: 0, w: Math.min(1, .55 + .5 * s) };   // 景物小，笔也细一点
    b.e = sheet(b); b.e._band = b;
    layer.appendChild(b.e); bands.push(b);
    return b;
  }
  function ink(b, g, list, upto) {
    ["b", "a", "r"].forEach(function (c) {
      g.strokeStyle = pen[c].color; g.lineWidth = pen[c].w * b.w; g.beginPath();
      list.forEach(function (k) {
        if (k.c !== c) return;
        var to = upto ? upto(k) * k.n : k.n, i = 1, a, z, r;
        if (!to) return;
        g.moveTo(k.p[0][0], k.p[0][1]);
        for (; i < k.p.length && k.at[i] <= to; i++) g.lineTo(k.p[i][0], k.p[i][1]);
        if (i < k.p.length && upto) { a = k.p[i - 1]; z = k.p[i]; r = (to - k.at[i - 1]) / (k.at[i] - k.at[i - 1] || 1); g.lineTo(a[0] + (z[0] - a[0]) * r, a[1] + (z[1] - a[1]) * r); }
      });
      g.stroke();
    });
  }
  /* 正在画的几笔放在上面一张透明纸上，画完一笔就落到底下那张，不再重画 */
  function show(b, quick) {
    if (b.on) return; b.on = true;
    var g = open(b, b.e), top, tg, t = 0;
    if (quick || still) { ink(b, g, b.list); b.list = []; return; }
    top = sheet(b); layer.insertBefore(top, b.e.nextSibling); tg = open(b, top);
    (function frame(now) {
      t = t || now; now = (now - t) / 1000;
      var live = [], done = [], wait = [];
      b.list.forEach(function (k) { (now >= k.t0 + k.dur ? done : now > k.t0 ? live : wait).push(k); });
      if (done.length) ink(b, g, done);
      tg.clearRect(0, 0, b.W, b.h);
      ink(b, tg, live, function (k) { var u = (now - k.t0) / k.dur; return u * (2 - u); });
      b.list = live.concat(wait);
      if (b.list.length) b.raf = requestAnimationFrame(frame); else top.remove();
    })(performance.now());
  }
  if ("IntersectionObserver" in window) io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { var b = e.target._band; io.unobserve(e.target); show(b, seen[b.key]); seen[b.key] = 1; } });
  }, { rootMargin: "0px 0px -8% 0px" });

  function layout() {
    queued = 0;
    var W = document.documentElement.clientWidth, box = main.getBoundingClientRect(), cs = getComputedStyle(main);
    var cl = box.left + parseFloat(cs.paddingLeft), cr = box.right - parseFloat(cs.paddingRight), wide = cl >= 150, phone = W < 600;
    /* 把卡片、标题按上下位置并成一排一排，找出两排之间的空当 */
    var rows = [];
    [].forEach.call(main.querySelectorAll("h1,h2,.track-filter,.riddle"), function (e) {
      var r = e.getBoundingClientRect(); if (!r.height) return;
      rows.push({ t: r.top - box.top, b: r.bottom - box.top, card: e.classList.contains("riddle"), x: e.classList.contains("riddle") ? [(r.left + r.right) / 2] : [] });
    });
    rows.sort(function (a, b) { return a.t - b.t; });
    var merged = [];
    rows.forEach(function (r) { var p = merged[merged.length - 1]; if (p && r.t < p.b) { p.b = Math.max(p.b, r.b); p.card = p.card || r.card; p.x = p.x.concat(r.x); } else merged.push(r); });
    var sign = [W, Math.round(cl)].concat(merged.map(function (r) { return Math.round(r.t) + "-" + Math.round(r.b); })).join();
    if (sign === last) return; last = sign;
    if (io) io.disconnect();
    bands.forEach(function (b) { cancelAnimationFrame(b.raf); }); bands = [];
    layer.textContent = ""; layer.style.left = -box.left + "px"; layer.style.width = W + "px";

    var n = 0, roll = off % chain.length;
    for (var i = 0; i < merged.length - 1; i++) {
      var a = merged[i], b = merged[i + 1], gap = b.t - a.b;
      if (!a.card || gap < 56) continue;
      /* 地平线以下的水纹、桥洞、脚步也要露出来，所以地平线离下一张卡片留一点距离 */
      var sc = pairs(n), flip = n % 10 > 4, L = flip ? sc[1] : sc[0], R = flip ? sc[0] : sc[1];
      var tall = phone ? Math.max(art[L].up, art[R].up) : 162, deep = phone ? Math.min(30, Math.max(art[L].down, art[R].down)) : 30, floor = b.t - (b.card ? 3 : 22);
      var s = Math.min((floor - a.b - 18) / (tall + deep), phone ? W * .485 / 320 : SIZE), fw = 320 * s;
      var y = floor - deep * s, up = y - a.b, bd = band(n, W, a.b, up + floor - y + (b.card ? 8 : 0), s), px = -12;
      n++;
      if (phone) {
        link(bd, sc[2], fw, W - fw, up, 2, W, s);
        feature(bd, L, s, 0, up, W, flip); feature(bd, R, s, W - fw, up, W, flip);
        continue;
      }
      /* 景物排在绳结与绳结之间，最外侧的不超出卡片边 */
      var stops = [cl - 18].concat(b.x.sort(function (p, q) { return p - q; }), [cr + 18]);
      for (var j = 0; j < stops.length - 1; j++) {
        var seg = stops[j + 1] - stops[j] - 36, m = Math.max(seg + 24 >= fw ? 1 : 0, Math.floor((seg + 60) / (fw + 100)));
        for (var q = 0; q < m; q++) {
          var fx = stops[j] + 18 + seg / m * (q + .5) - fw / 2, name = chain[roll++ % chain.length];
          if (name === "cloud") { feature(bd, name, s * .8, fx + fw * .1, up - 26 * s, W); continue; }   // 云和鹤在天上，线从下面过
          link(bd, "land", px, fx, up, 3, W, s); feature(bd, name, s, fx, up, W); px = fx + fw;
        }
      }
      link(bd, "land", px, W + 12, up, 3, W, s);
    }
    /* 页尾：整段归途连成一幅 */
    var end = merged[merged.length - 1], room = box.height - end.b;
    if (end.card && room > 120) {
      var set = (off >> 2) % ENDS.length, all = wide ? ENDS[set] : [ENDS[set][6], ENDS[set][7]];
      var h = room - 24, es = wide ? Math.min(.92, (h - 40) / 172) : Math.min((h - 24) / 168, W / 2 / 320);
      var cnt = wide ? Math.max(2, Math.floor((W + 40) / (320 * es + 12))) : 2;
      var pick = cnt >= all.length ? all : set ? all.filter(function (x, k) { return k * cnt % all.length < cnt; }) : ({ 2: ["bridge", "village"], 3: ["hills", "bridge", "village"], 4: ["hills", "bridge", "express", "village"], 5: ["hills", "bridge", "express", "village", "table"], 6: ["hills", "bridge", "express", "walker", "village", "table"], 7: ["hills", "boat", "bridge", "express", "walker", "village", "table"] })[cnt];
      if (!wide) pick = all;
      var step = W / pick.length, by = h - (wide ? 46 : 16), sv = band("end", W, box.height - h, h, es); px = -12;
      pick.forEach(function (name, k) {
        var x = step * k + (step - 320 * es) / 2;
        link(sv, "land", px, x, by, 3, W, es); feature(sv, name, es, x, by, W); px = x + 320 * es;
      });
      link(sv, "land", px, W + 12, by, 3, W, es);
    }
    bands.forEach(function (b) { if (io) io.observe(b.e); else show(b, true); });
  }
  function ask() { if (!queued) queued = requestAnimationFrame(layout); }
  addEventListener("resize", ask);
  if ("ResizeObserver" in window) new ResizeObserver(ask).observe(main);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ask);
  main.addEventListener("click", function () { setTimeout(ask, 0); });
  ask();
})();
