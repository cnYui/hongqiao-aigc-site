/* 收图服务的接口地址 → window.SITE_API（空字符串 = 不连）。
   config.js 里 api 写 "auto"（默认）：网站放在服务器上时，就是网站所在目录下的 ./api；本地双击打开文件时为空。也可以直接写完整地址。 */
(function () {
  var cfg = (window.SITE && window.SITE.api) || "", web = /^https?:/.test(location.protocol);
  window.SITE_API = cfg === "auto" ? (web ? location.href.replace(/[?#].*$/, "").replace(/[^\/]*$/, "") + "api" : "") : cfg;
  if (window.SITE && SITE.submitApi === "auto") SITE.submitApi = window.SITE_API ? window.SITE_API + "/register" : "";   // 报名和投稿图片用同一个服务
})();
