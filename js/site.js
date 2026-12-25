(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var SITE = window.SITE, WORKS = window.WORKS, AWARDS = window.AWARDS, GROUPS = window.GROUPS, TRACKS = window.TRACKS;
  var page = document.body.getAttribute("data-page");
  var params = new URLSearchParams(location.search);
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* 隐私模式下不保存 */ } }
  };
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return "&#" + c.charCodeAt(0) + ";"; }); }

  /* ---------- 中英切换：英文写在 js/en.js，键就是页面上的中文 ---------- */
  var lang = store.get("hq-lang") === "en" ? "en" : "zh";
  var ATTRS = ["alt", "aria-label", "placeholder", "title"];
  function tr(zh) { return lang === "en" && window.EN[zh] !== undefined ? window.EN[zh] : zh; }
  function translate(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = walker.nextNode())) {
      if (/^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)) continue;
      if (n._zh === undefined) n._zh = n.nodeValue;
      var key = n._zh.trim().replace(/\s+/g, " ");
      if (key) n.nodeValue = lang === "en" && window.EN[key] !== undefined ? n._zh.replace(n._zh.trim(), function () { return window.EN[key]; }) : n._zh;
    }
    $$("[alt],[aria-label],[placeholder],[title]", root).forEach(function (el) {
      el._zh = el._zh || {};
      ATTRS.forEach(function (a) {
        if (!el.hasAttribute(a)) return;
        if (el._zh[a] === undefined) el._zh[a] = el.getAttribute(a);
        el.setAttribute(a, tr(el._zh[a]));
      });
    });
  }
  var titleZh = document.title;
  function setLang(next) {
    lang = next; store.set("hq-lang", next);
    document.documentElement.lang = next === "en" ? "en" : "zh-CN";
    translate(document.body);
    $$("img[data-en-src]").forEach(function (el) { /* 英文版换成英文 LOGO */
      el._srcZh = el._srcZh || el.getAttribute("src");
      el.setAttribute("src", next === "en" ? el.getAttribute("data-en-src") : el._srcZh);
    });
    document.title = titleZh.split(" · ").map(tr).join(" · ");
    $$("[data-lang]").forEach(function (b) {
      var on = b.getAttribute("data-lang") === next;
      b.setAttribute("aria-pressed", on);
      toggle(b, on, ["bg-palace-card", "text-palace-ink"], ["text-palace-ink-muted"]);
    });
  }
  function toggle(el, on, yes, no) {
    yes.forEach(function (c) { el.classList.toggle(c, on); });
    no.forEach(function (c) { el.classList.toggle(c, !on); });
  }
  var LINE_ON = ["border-palace-vermilion", "text-palace-vermilion"], LINE_OFF = ["border-transparent", "text-palace-ink-muted"];

  /* ---------- 公用片段 ---------- */
  var EYE = '<svg class="w-4 h-4" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.1" aria-hidden="true"><rect x="1.5" y="3" width="13" height="10" rx="1.5"/><path d="M6.6 5.8L10.2 8L6.6 10.2Z"/></svg>';
  var HEART = '<svg class="w-4 h-4" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.1" aria-hidden="true"><path d="M8 13.4C3.6 10.4 1.8 8 1.8 5.7C1.8 3.8 3.2 2.6 4.8 2.6C6.2 2.6 7.3 3.4 8 4.7C8.7 3.4 9.8 2.6 11.2 2.6C12.8 2.6 14.2 3.8 14.2 5.7C14.2 8 12.4 10.4 8 13.4Z"/></svg>';
  function num(n) {
    if (n < 10000) return n.toLocaleString("en-US");
    return lang === "en" ? (n / 1000).toFixed(1) + "k" : (n / 10000).toFixed(1) + "万";
  }
  function byId(id) { return WORKS.filter(function (w) { return w.id === id; })[0]; }
  function awardOf(id) { return AWARDS.filter(function (a) { return a.work === id; })[0]; }
  function href(w) { return "work.html?id=" + encodeURIComponent(w.id); }
  function chip(t) { return '<span class="px-gutter-sm py-gutter-xs rounded-sm bg-palace-silk text-palace-ink-muted font-label text-label-sm">' + esc(t) + "</span>"; }
  function card(w) {
    var a = awardOf(w.id);
    return '<a href="' + href(w) + '" class="work-card riddle group min-w-0">' +
      '<div class="relative overflow-hidden rounded-sm aspect-video bg-palace-silk border border-palace-border">' +
      '<img src="' + esc(w.cover) + '" alt="' + esc(w.title) + '" loading="lazy" class="w-full h-full object-cover">' +
      (a ? '<span class="absolute bottom-2 left-2 px-gutter-sm py-gutter-xs rounded-sm bg-palace-vermilion text-light-on-primary font-label text-label-sm">' + esc(a.name) + "</span>" : "") +
      '<span class="absolute top-2 right-2 px-gutter-sm py-gutter-xs rounded-sm bg-palace-ink/75 text-light-on-primary font-label text-label-sm">' + esc(w.length) + "</span></div>" +
      '<div class="flex flex-col gap-gutter-xs p-gutter-sm pt-gutter-md flex-1">' +
      '<h3 class="font-title text-title-lg text-palace-ink truncate">' + esc(w.title) + "</h3>" +
      '<p class="font-body text-label-sm text-palace-gold flex flex-wrap gap-x-gutter-sm"><span>' + GROUPS[w.group] + "</span><span>" + TRACKS[w.track] + "</span>" + w.tags.map(function (t) { return "<span>" + esc(t) + "</span>"; }).join("") + "</p>" +
      '<div class="mt-auto pt-gutter-sm flex items-center justify-between gap-gutter-sm font-label text-label-sm text-palace-ink-muted"><span class="truncate">' + esc(w.author) + '</span><span class="flex items-center gap-gutter-md shrink-0">' +
      '<span class="inline-flex items-center gap-gutter-xs" title="播放">' + EYE + num(w.views) + '</span><span class="inline-flex items-center gap-gutter-xs" title="喜欢">' + HEART + num(w.likes) + "</span></span></div></div></a>";
  }
  function fill(el, html) { el.innerHTML = html; translate(el); }

  var dialog = $("#notice");
  function notice(title, text) {
    fill($("#notice-title"), esc(title)); fill($("#notice-text"), esc(text));
    dialog.showModal();
  }
  dialog.addEventListener("click", function (e) { if (e.target === dialog || e.target.closest("[data-close]")) dialog.close(); });

  /* ---------- 报名入口 ---------- */
  $$("[data-register]").forEach(function (a) {
    var t = a.getAttribute("data-register"), u = SITE.registerUrl;
    a.href = t ? u + (u.indexOf("?") < 0 ? "?" : "&") + "track=" + t : u;
  });
  $$("[data-email]").forEach(function (a) { a.href = "mailto:" + SITE.email; a.textContent = SITE.email; });

  /* ---------- 二级导航：随滚动高亮 ---------- */
  function spy() {
    var links = $$("[data-spy]"), secs = links.map(function (l) { return $(l.getAttribute("href")); });
    if (!links.length) return;
    var bar = links[0].parentNode, head = $("header"), last = -1, ticking = false;
    function run() {
      ticking = false;
      var y = head.offsetHeight + 60, cur = 0;
      secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= y) cur = i; });
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2 && secs[secs.length - 1].getBoundingClientRect().top < innerHeight * .6) cur = secs.length - 1;
      if (cur === last) return; last = cur;
      links.forEach(function (l, i) {
        toggle(l, i === cur, LINE_ON, LINE_OFF);
        if (i === cur) { l.setAttribute("aria-current", "true"); bar.scrollTo({ left: l.offsetLeft - bar.clientWidth / 2 + l.offsetWidth / 2, behavior: "smooth" }); }
        else l.removeAttribute("aria-current");
      });
    }
    addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(run); } }, { passive: true });
    run();
  }

  /* ---------- 首页 ---------- */
  function home() {
    var tabs = $$(".track-tab");
    function activate(n, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute("data-track-target") === String(n);
        t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
        toggle(t, on, LINE_ON, LINE_OFF);
        if (on && focus) t.focus();
      });
      $$(".track-panel").forEach(function (p) { p.hidden = p.id !== "panel-track-" + n; });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { activate(i + 1); });
      t.addEventListener("keydown", function (e) {
        var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (d) { e.preventDefault(); activate((i + d + tabs.length) % tabs.length + 1, true); }
      });
    });
    $$("[data-track-jump]").forEach(function (b) {
      b.addEventListener("click", function () { activate(b.getAttribute("data-track-jump")); $("#track-showcase").scrollIntoView({ behavior: "smooth" }); });
    });
    $("#review-grid").innerHTML = WORKS.slice().sort(function (a, b) { return b.views - a.views; }).slice(0, 8).map(function (w) {
      return '<a href="' + href(w) + '" class="group flex flex-col gap-gutter-sm min-w-0"><span class="relative overflow-hidden rounded-DEFAULT aspect-video bg-palace-silk border border-palace-gold-line group-hover:border-palace-vermilion transition-colors duration-state-change">' +
        '<img src="' + esc(w.cover) + '" alt="' + esc(w.title) + '" loading="lazy" class="w-full h-full object-cover"><span class="play-dot" aria-hidden="true"></span></span>' +
        '<span class="font-label text-label-sm text-palace-vermilion flex gap-gutter-sm"><span>' + GROUPS[w.group] + "</span><span>" + TRACKS[w.track] + '</span></span><span class="font-title text-title-lg text-palace-ink truncate">' + esc(w.title) + '</span><span class="font-body text-label-sm text-palace-ink-muted line-clamp-2">' + esc(w.intro) + "</span></a>";
    }).join("");
  }

  /* ---------- 参赛作品 ---------- */
  function entries() {
    var state = { group: GROUPS[params.get("group")] ? params.get("group") : "", track: TRACKS[params.get("track")] ? params.get("track") : "", sort: params.get("sort") === "new" ? "new" : "hot" };
    function render() {
      var list = WORKS.filter(function (w) { return (!state.group || w.group === state.group) && (!state.track || String(w.track) === state.track); })
        .sort(function (a, b) { return state.sort === "new" ? b.date.localeCompare(a.date) : b.views - a.views; });
      $("#entry-count").textContent = list.length;
      fill($("#entry-grid"), list.map(card).join(""));
      $("#entry-empty").hidden = list.length > 0;
      $$("[data-filter]").forEach(function (b) {
        var k = b.getAttribute("data-filter"), on = state[k] === b.getAttribute("data-value");
        b.setAttribute("aria-pressed", on);
        if (k === "group") toggle(b, on, LINE_ON, LINE_OFF);
        else if (k === "track") toggle(b, on, ["border-palace-vermilion", "text-palace-vermilion", "bg-palace-vermilion-soft"], ["border-palace-gold-line", "text-palace-ink-muted"]);
        else toggle(b, on, ["text-palace-vermilion"], ["text-palace-ink-muted"]);
      });
      var q = new URLSearchParams();
      if (state.group) q.set("group", state.group);
      if (state.track) q.set("track", state.track);
      if (state.sort === "new") q.set("sort", "new");
      try { history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "")); } catch (e) { /* 本地文件不支持时忽略 */ }
    }
    $$("[data-filter]").forEach(function (b) { b.addEventListener("click", function () { state[b.getAttribute("data-filter")] = b.getAttribute("data-value"); render(); }); });
    $("#entry-reset").addEventListener("click", function () { state.group = state.track = ""; render(); });
    document.addEventListener("langchange", render);
    render();
  }

  /* ---------- 获奖作品 ---------- */
  function awards() {
    var track = TRACKS[params.get("track")] ? params.get("track") : "";
    function inTrack(w) { return !track || String(w.track) === track; }
    function render() {
      $$("[data-awards]").forEach(function (box) {
        var rows = AWARDS.filter(function (a) { return a.group === box.getAttribute("data-awards") && inTrack(byId(a.work)); });
        box.parentNode.hidden = !rows.length;
        fill(box, rows.map(function (a) {
          var w = byId(a.work);
          return '<article class="riddle riddle-wide flex flex-col gap-gutter-lg">' +
            '<div class="flex flex-col md:flex-row md:items-end justify-between gap-gutter-sm"><div class="flex items-center gap-gutter-md"><img src="assets/kv/laurel.svg" alt="" width="64" height="48"><div><p class="font-label text-label-sm text-palace-gold">虹桥国际科技周</p><h3 class="font-headline text-headline-md text-palace-ink">' + esc(a.name) + '</h3></div></div><p class="font-body text-body-md text-palace-ink-muted md:text-right">' + esc(a.desc) + "</p></div>" +
            '<a href="' + href(w) + '" class="award-row group grid md:grid-cols-12 gap-gutter-lg"><span class="relative md:col-span-5 overflow-hidden rounded-DEFAULT aspect-video bg-palace-silk border border-palace-gold-line group-hover:border-palace-vermilion transition-colors duration-state-change"><img src="' + esc(w.cover) + '" alt="' + esc(w.title) + '" loading="lazy" class="w-full h-full object-cover"><span class="play-dot" aria-hidden="true"></span></span>' +
            '<span class="md:col-span-7 flex flex-col gap-gutter-sm"><span class="font-headline text-headline-md text-palace-ink group-hover:text-palace-vermilion transition-colors duration-state-change">' + esc(w.title) + '</span><span class="font-label text-label-sm text-palace-gold flex flex-wrap gap-gutter-sm"><span>' + esc(w.author) + "</span><span>" + TRACKS[w.track] + "</span><span>" + esc(w.length) + '</span></span><span class="md:mt-auto font-body text-body-md text-palace-ink-muted max-w-prose">' + esc(w.intro) + "</span></span></a></article>";
        }).join(""));
      });
      var rest = WORKS.filter(function (w) { return !awardOf(w.id) && inTrack(w); });
      $("#shortlist").hidden = !rest.length;
      fill($("#finalists"), rest.map(card).join(""));
      $$("[data-filter=track]").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-value") === track); });
    }
    $$("[data-filter=track]").forEach(function (b) { b.addEventListener("click", function () { track = b.getAttribute("data-value"); render(); }); });
    document.addEventListener("langchange", render);
    render();
  }

  /* ---------- 作品详情 ---------- */
  function work() {
    var w = byId(params.get("id"));
    if (!w) { $("#work-main").hidden = true; $("#work-missing").hidden = false; return; }
    var a = awardOf(w.id), liked = store.get("hq-like-" + w.id) === "1";
    function render() {
      var box = $("#player");
      fill(box, w.video
        ? '<video src="' + esc(w.video) + '" poster="' + esc(w.cover) + '" controls playsinline class="w-full h-full object-cover"></video>'
        : '<button type="button" id="play" aria-label="播放" class="group block w-full h-full"><img src="' + esc(w.cover) + '" alt="' + esc(w.title) + '" class="w-full h-full object-cover"><span class="play-dot play-dot-lg" aria-hidden="true"></span></button>');
      if (!w.video) $("#play").addEventListener("click", function () { notice("影片待接入", "影片正在整理，稍后上线。"); });
      fill($("#work-crumb"), esc(w.title)); fill($("#work-title"), esc(w.title));
      titleZh = w.title + " · 虹桥国际科技周黑客松"; document.title = titleZh.split(" · ").map(tr).join(" · ");
      fill($("#work-author"), esc(w.author)); fill($("#work-intro"), esc(w.intro));
      fill($("#work-award"), a ? '<span class="px-gutter-sm py-gutter-xs rounded-sm bg-palace-vermilion-soft text-palace-vermilion font-label text-label-sm">' + esc(a.name) + "</span>" : "");
      fill($("#work-tags"), w.tags.map(chip).join(""));
      var rows = [["组别", GROUPS[w.group]], ["赛道", TRACKS[w.track]], ["时长", w.length], ["提交日期", w.date], ["播放", num(w.views)]];
      fill($("#work-facts"), rows.map(function (r) { return '<div class="flex justify-between gap-gutter-md py-gutter-sm"><dt class="text-palace-ink-muted">' + r[0] + '</dt><dd class="text-palace-ink">' + esc(r[1]) + "</dd></div>"; }).join(""));
      $("#like-count").textContent = num(w.likes + (liked ? 1 : 0));
      $("#like").setAttribute("aria-pressed", liked);
      toggle($("#like"), liked, ["bg-palace-vermilion", "text-light-on-primary"], ["bg-palace-card", "text-palace-vermilion"]);
      fill($("#related"), WORKS.filter(function (x) { return x.id !== w.id && (x.track === w.track || x.group === w.group); }).sort(function (x, y) { return (y.track === w.track) - (x.track === w.track) || y.views - x.views; }).slice(0, 3).map(card).join(""));
    }
    $("#like").addEventListener("click", function () { liked = !liked; store.set("hq-like-" + w.id, liked ? "1" : "0"); render(); });
    $("#share").addEventListener("click", function () {
      var ok = function () { notice("链接已复制", "可以直接粘贴给朋友。"); }, no = function () { notice("复制这个链接", location.href); };
      if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(ok, no); else no();
    });
    document.addEventListener("langchange", render);
    render();
  }

  /* ---------- 参赛报名 ---------- */
  function register() {
    var form = $("#register-form"), t = params.get("track");
    if (TRACKS[t]) form.elements.track.value = t;
    var intro = form.elements.intro, count = $("#intro-count");
    intro.addEventListener("input", function () { count.textContent = intro.value.length; });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = $$("input,textarea", form).filter(function (el) { return !el.checkValidity(); });
      $$("[data-error]", form).forEach(function (p) {
        var names = p.getAttribute("data-error");
        var miss = bad.filter(function (el) { return el.name === names; })[0];
        p.hidden = !miss;
        $$('[name="' + names + '"]', form).forEach(function (el) { if (miss) el.setAttribute("aria-invalid", "true"); else el.removeAttribute("aria-invalid"); });
        if (miss) fill(p, miss.validity.valueMissing ? p.getAttribute("data-empty") : p.getAttribute("data-format") || p.getAttribute("data-empty"));
      });
      if (bad.length) { bad[0].focus(); return; }
      var btn = $("[type=submit]", form);
      if (!SITE.submitApi) { notice("填写无误", "报名接口还没有接入，这次填写的内容没有发送。"); return; }
      btn.disabled = true;
      fetch(SITE.submitApi, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(Object.fromEntries(new FormData(form))) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok && j.ok, error: j.error }; }); })
        .then(function (r) {
          if (!r.ok) { notice("提交失败", r.error || "内容还在页面上，请稍后再试一次。"); return; }
          notice("报名成功", "我们会通过邮箱与你联系。"); form.reset(); count.textContent = "0";
        })
        .catch(function () { notice("提交失败", "内容还在页面上，请稍后再试一次。"); })
        .then(function () { btn.disabled = false; });
    });
  }

  ({ home: home, entries: entries, awards: awards, work: work, register: register, contribute: function () {} })[page]();   // 投稿页有自己的脚本 js/contribute.js
  spy();
  $$("[data-lang]").forEach(function (b) {
    b.addEventListener("click", function () { setLang(b.getAttribute("data-lang")); document.dispatchEvent(new Event("langchange")); });
  });
  setLang(lang);
  if (lang === "en") document.dispatchEvent(new Event("langchange"));
  if (location.hash && $(location.hash)) $(location.hash).scrollIntoView();
})();
