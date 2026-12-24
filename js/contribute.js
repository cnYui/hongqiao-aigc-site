/* 素材征集页：选图 → 浏览器里缩到 1600 像素并重新编码（顺带去掉照片里的位置等信息）→ 发给收图服务。网站只收图，不审核；主办方在飞书表格里挑选。 */
(function () {
  var form = document.getElementById("contribute-form");
  if (!form) return;
  var api = window.SITE_API || "";
  var lang = function () { try { return localStorage.getItem("hq-lang") === "en" ? "en" : "zh"; } catch (e) { return "zh"; } };
  var T = function (zh) { return lang() === "en" && window.EN && window.EN[zh] !== undefined ? window.EN[zh] : zh; };
  var $ = function (s) { return form.querySelector(s); };
  var input = form.elements.image, prev = $(".drop-img"), drop = $(".drop"), btn = $("[type=submit]"), picked = null;

  function say(title, text) {
    var d = document.getElementById("notice");
    d.querySelector("#notice-title").textContent = T(title); d.querySelector("#notice-text").textContent = T(text);
    d.showModal();
  }
  function err(key, msg) { var p = form.querySelector('[data-error="' + key + '"]'); if (!p) return; p.hidden = !msg; p.textContent = msg ? T(msg) : ""; }
  function clearErr() { ["image", "names", "region", "email", "agree"].forEach(function (k) { err(k, ""); }); }

  function pick(f) {
    err("image", "");
    if (!f) return;
    if (!/^image\/(jpeg|png|webp)$/.test(f.type)) { err("image", "只收 JPG、PNG、WebP 图片"); return; }
    if (f.size > 25 * 1048576) { err("image", "原图太大了，请换一张小于 25 MB 的"); return; }
    picked = f;
    if (prev.src) URL.revokeObjectURL(prev.src);
    prev.src = URL.createObjectURL(f); prev.hidden = false;
  }
  input.addEventListener("change", function () { pick(input.files[0]); });
  ["dragenter", "dragover"].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.add("is-over"); }); });
  ["dragleave", "drop"].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.remove("is-over"); }); });
  drop.addEventListener("drop", function (e) { if (e.dataTransfer.files[0]) pick(e.dataTransfer.files[0]); });

  /* 缩小并重新编码成 JPEG（透明底铺成白色）；超过 3.5 MB 就降低画质再试 */
  function shrink(file) {
    return new Promise(function (resolve, reject) {
      var url = URL.createObjectURL(file), im = new Image();
      im.onload = function () {
        URL.revokeObjectURL(url);
        var k = Math.min(1, 1600 / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.round(im.naturalWidth * k), h = Math.round(im.naturalHeight * k);
        var c = document.createElement("canvas"); c.width = w; c.height = h;
        var g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.drawImage(im, 0, 0, w, h);
        var q = .88;
        (function enc() {
          c.toBlob(function (b) {
            if (!b) return reject(new Error("encode"));
            if (b.size > 3.5 * 1048576 && q > .5) { q -= .15; return enc(); }
            resolve(b);
          }, "image/jpeg", q);
        })();
      };
      im.onerror = function () { URL.revokeObjectURL(url); reject(new Error("decode")); };
      im.src = url;
    });
  }

  form.addEventListener("input", function () { clearErr(); });
  form.addEventListener("change", function () { clearErr(); });

  form.addEventListener("submit", function (e) {
    e.preventDefault(); clearErr();
    var f = form.elements, bad = null;
    if (!picked) { err("image", "请先选择一张图片"); bad = bad || input; }
    if (!f.zh.value.trim() || !f.en.value.trim()) { err("names", "请填写图片的中文名和英文名"); bad = bad || (f.zh.value.trim() ? f.en : f.zh); }
    if (!f.region.value) { err("region", "请选择图片对应的地区"); bad = bad || f.region; }
    if (!/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/.test(f.email.value.trim())) { err("email", "请填写正确的邮箱，仅主办方可见"); bad = bad || f.email; }
    if (!f.ai.checked || !f.rights.checked) { err("agree", "请先勾选两条声明"); bad = bad || (f.ai.checked ? f.rights : f.ai); }
    if (bad) { bad.scrollIntoView({ block: "center" }); if (bad.focus) bad.focus({ preventScroll: true }); return; }
    if (!api) { say("收图服务还没有开通", "这个页面需要放在服务器上才能收图，本地打开时没有发送。"); return; }
    btn.disabled = true;
    shrink(picked).then(function (blob) {
      var fd = new FormData(form);
      fd.set("image", blob, "photo.jpg");
      fd.set("show", f.show.checked ? "on" : "");
      return fetch(api + "/submit", { method: "POST", body: fd });
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok && j.ok, status: r.status, error: j.error }; });
    }).then(function (r) {
      if (r.ok) {
        say("收到了", "谢谢你！主办方会统一挑选，入选的图会出现在首页轮播里，并通过邮箱联系你。");
        form.reset(); picked = null; prev.hidden = true; prev.removeAttribute("src");
      } else if (r.status === 404) say("收图服务还没有开通", "请稍后再来。");
      else say("没能提交", r.error || "请稍后再试一次。");
    }).catch(function (x) {
      say("没能提交", x && x.message === "decode" ? "这张图读不出来，请换一张 JPG、PNG 或 WebP。" : "网络出了点问题，填的内容还在页面上，请再试一次。");
    }).then(function () { btn.disabled = false; });
  });
})();
