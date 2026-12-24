{
  const $ = (s, r = document) => [...r.querySelectorAll(s)];
  const links = window.SITE?.links ?? {}, EN = window.EN ?? {};

  // 中英切换：中文以 HTML 原文为准
  const ZH = { docTitle: document.title };
  for (const el of $("[data-i18n]")) ZH[el.dataset.i18n] ??= el.textContent;
  let lang = "zh";
  const setLang = next => {
    lang = next === "en" ? "en" : "zh";
    const dict = lang === "en" ? EN : ZH;
    document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
    document.title = dict.docTitle ?? ZH.docTitle;
    for (const el of $("[data-i18n]")) el.textContent = dict[el.dataset.i18n] ?? ZH[el.dataset.i18n];
    for (const b of $("[data-lang]")) b.setAttribute("aria-pressed", b.dataset.lang === lang);
    try { localStorage.setItem("lang", lang); } catch {}
  };
  for (const b of $("[data-lang]")) b.addEventListener("click", () => setLang(b.dataset.lang));
  let saved;
  try { saved = localStorage.getItem("lang"); } catch {}
  if (saved === "en") setLang("en");

  // 报名、提交、作品页入口
  const NOTICE = {
    zh: {
      register: ["报名通道尚未开放", "开放时间确定后会在本页公布。"],
      submit: ["作品提交尚未开放", "报名开始后即可在此提交作品。"],
      entries: ["参赛作品尚未公开", "作品征集结束后在此展示。"],
      winners: ["获奖作品尚未揭晓", "评审结束后在此公布。"],
    },
    en: {
      register: ["Registration is not open yet", "The opening date will be announced on this page."],
      submit: ["Submissions are not open yet", "You can submit here once registration starts."],
      entries: ["Entries are not public yet", "They will be shown here after submissions close."],
      winners: ["Winners are not announced yet", "Results will be posted here after judging."],
    },
  };
  const dialog = document.getElementById("notice");
  for (const a of $("[data-action]")) {
    const url = links[a.dataset.action];
    if (url) {
      const u = new URL(url, location.href);
      if (a.dataset.track) u.searchParams.set("track", a.dataset.track);
      a.href = u.href;
      if (u.origin !== location.origin) { a.target = "_blank"; a.rel = "noopener"; }
      continue;
    }
    a.addEventListener("click", e => {
      e.preventDefault();
      const [t, d] = NOTICE[lang][a.dataset.action];
      document.getElementById("notice-t").textContent = t;
      document.getElementById("notice-d").textContent = d;
      dialog.showModal();
    });
  }
  dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });

  // 手机菜单
  const menu = document.getElementById("menu"), nav = document.getElementById("nav");
  const toggle = open => { menu.setAttribute("aria-expanded", open); nav.classList.toggle("open", open); };
  menu.addEventListener("click", () => toggle(menu.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", e => { if (e.target.closest("a")) toggle(false); });
  addEventListener("keydown", e => { if (e.key === "Escape") toggle(false); });

  // 当前栏目高亮
  const spy = new IntersectionObserver(entries => {
    for (const e of entries) for (const a of $("#nav a")) {
      if (a.getAttribute("href") !== "#" + e.target.id) continue;
      if (e.isIntersecting) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    }
  }, { rootMargin: "-45% 0px -50%" });
  for (const s of $("main section[id]")) spy.observe(s);
}
