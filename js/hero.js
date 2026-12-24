/* 首页轮播：每张图停约 5 秒，慢慢淡入淡出，图下方是中英文名。
   图来自 js/slides.js（每条 {src, zh, en}，想给某张图加署名就多写一个 by 字段）。选手投稿的图由主办方在飞书里挑选，选中的加进 slides.js 即可。 */
(function () {
  var box = document.querySelector(".hero-slides"), cap = document.querySelector(".hero-cap"), hero = document.getElementById("top");
  if (!box || !cap) return;
  var imgs = box.querySelectorAll("img"), B = cap.querySelector("b"), I = cap.querySelector("i"), E = cap.querySelector("em");
  var list = (window.HERO_SLIDES || []).slice(), HOLD = 5200, front = 0, at = 0, timer = 0, inView = true, hidden = false, busy = false;
  if (!list.length) return;

  function caption(s, quick) {
    cap.classList.remove("is-on");
    setTimeout(function () {
      B.textContent = s.zh; I.textContent = s.en; E.textContent = s.by ? "图 · " + s.by : "";
      cap.classList.add("is-on");
    }, quick ? 0 : 520);
  }

  function show(i) {
    var s = list[i], back = imgs[1 - front], cur = imgs[front];
    busy = true;
    function go() {
      back.classList.remove("zoom"); void back.offsetWidth;
      back.classList.add("is-on", "zoom");
      cur.classList.remove("is-on");
      front = 1 - front; at = i; busy = false;
      caption(s);
      var nx = list[(i + 1) % list.length]; if (nx) { var p = new Image(); p.src = nx.src; }   // 提前拉下一张
      arm();
    }
    back.onload = back.onerror = null;
    if (back.getAttribute("src") === s.src && back.complete) return go();
    back.onload = go;
    back.onerror = function () { list.splice(i, 1); busy = false; at = Math.max(0, i - 1); arm(); };   // 这张图读不出来就跳过
    back.src = s.src;
  }

  function next() { if (!busy && list.length > 1) show((at + 1) % list.length); }
  function arm() { clearTimeout(timer); if (inView && !hidden) timer = setTimeout(next, HOLD); }

  /* 第一张已经在页面里（首屏先出图），只补图名并开始计时 */
  imgs[0].classList.add("zoom");
  caption(list[0], true);
  var first = new Image(); first.src = (list[1] || {}).src || "";
  arm();

  if ("IntersectionObserver" in window && hero) new IntersectionObserver(function (e) { inView = e[0].isIntersecting; arm(); }, { threshold: .05 }).observe(hero);
  document.addEventListener("visibilitychange", function () { hidden = document.hidden; arm(); });
  if (hero) hero.addEventListener("click", function (ev) { if (!ev.target.closest("a,button")) { clearTimeout(timer); next(); } });
})();
