/* 首页短片首图：顶栏随滚动由透明变实色；短片滚出屏幕时暂停；手机上自动播放被拦时想办法放起来 */
(function () {
  var head = document.querySelector("header"), hero = document.getElementById("top"), v = document.querySelector(".hero-video"), btn = document.querySelector(".hero-play");
  if (!head || !hero) return;
  function bar() { head.classList.toggle("is-solid", scrollY > hero.offsetHeight - head.offsetHeight - 24); }
  addEventListener("scroll", bar, { passive: true }); addEventListener("resize", bar); bar();
  if (!v) return;

  var inView = true, tried = false;
  function go() {
    v.muted = true; v.defaultMuted = true;
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  }
  function sync() { if (btn) btn.hidden = !(tried && inView && v.paused); }

  if ("IntersectionObserver" in window) new IntersectionObserver(function (e) {
    inView = e[0].isIntersecting;
    if (inView) go(); else v.pause();
    sync();
  }, { threshold: .05 }).observe(hero);

  /* 微信（iOS 和安卓）要等 JSBridge 就绪才允许自动播放；系统「低电量模式」下 Safari 会拦，要点一下才放 */
  go();
  v.addEventListener("loadeddata", go);
  v.addEventListener("canplay", go);
  v.addEventListener("playing", sync);
  v.addEventListener("pause", sync);
  document.addEventListener("WeixinJSBridgeReady", go);
  document.addEventListener("visibilitychange", function () { if (!document.hidden && inView) go(); });
  addEventListener("pageshow", function () { if (inView) go(); });
  ["touchend", "pointerup", "click", "keydown"].forEach(function (t) {
    addEventListener(t, function () { if (inView && v.paused) go(); }, { passive: true });
  });
  if (btn) btn.addEventListener("click", function (ev) { ev.stopPropagation(); go(); });
  setTimeout(function () { tried = true; sync(); }, 1600);
})();
