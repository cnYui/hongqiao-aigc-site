// 收件服务：接收选手投稿的图片（submit）和参赛报名（register），不做审核（网站里没有区分选手和主办方的账号）。
// 收到的图连同中英文名、邮箱、类别、地区都存在数据目录里，由 tools/feishu_inbox.py 按提交先后转进飞书多维表格，主办方在飞书里挑选。
// 只用 Node 自带模块，不用 npm install。运行：node hongqiao-api.mjs
// 环境变量：PORT（默认 4180）  DATA（数据目录，默认 ./data）  BASE（网站前缀，默认 /hongqiao）  STATIC（只在本机调试时用：同时托管网站文件）
import http from "node:http";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PORT = +process.env.PORT || 4180;
const DATA = path.resolve(process.env.DATA || path.join(HERE, "data"));
const BASE = (process.env.BASE || "/hongqiao").replace(/\/$/, "");
const STATIC = process.env.STATIC ? path.resolve(process.env.STATIC) : "";
const API = BASE + "/api";
const MAX_BODY = 6 * 1024 * 1024, MAX_IMG = 4 * 1024 * 1024, MAX_UNSENT = 600;
/* 类别和地区：要和网站表单（js/contribute.js 的 CATS / REGIONS）、飞书表里的选项保持一致 */
const CATS = ["地域美食", "城市地标", "春节年味", "回家路上", "其他"];
const REGIONS = "北京 天津 上海 重庆 河北 山西 辽宁 吉林 黑龙江 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 海南 四川 贵州 云南 陕西 甘肃 青海 台湾 内蒙古 广西 西藏 宁夏 新疆 香港 澳门 海外".split(" ");
const MAIL = /^[^\s@<>]{1,64}@[^\s@<>]{1,200}\.[^\s@<>]{2,}$/;

fs.mkdirSync(path.join(DATA, "img"), { recursive: true });
const DB = path.join(DATA, "items.json"), TOKEN_FILE = path.join(DATA, "admin-token.txt");

/* ---- 取件口令：存在数据目录的 admin-token.txt 里，没有就生成一个；想换就直接改这个文件，重启服务生效。只有转飞书的脚本会用 ---- */
if (!fs.existsSync(TOKEN_FILE)) fs.writeFileSync(TOKEN_FILE, crypto.randomBytes(18).toString("base64url") + "\n", { mode: 0o600 });
const TOKEN = fs.readFileSync(TOKEN_FILE, "utf8").trim();
const sha = (s) => crypto.createHash("sha256").update(String(s)).digest();
const isAdmin = (req) => crypto.timingSafeEqual(sha(req.headers["x-admin-token"] || ""), sha(TOKEN));

/* ---- 数据：一个 JSON 文件，写入时先写临时文件再改名，进程里排队写 ---- */
let items = [];
try { items = JSON.parse(fs.readFileSync(DB, "utf8")); } catch { items = []; }
let writing = Promise.resolve();
const save = () => (writing = writing.then(() => {
  const tmp = DB + ".tmp"; fs.writeFileSync(tmp, JSON.stringify(items, null, 1)); fs.renameSync(tmp, DB);
}));

/* ---- 报名：单独一个 regs.json，含邮箱，只有本机用户能读。文件坏了就留一份备份再从空的开始，不覆盖原文件 ---- */
const REG_DB = path.join(DATA, "regs.json"), MAX_REG = 5000;
let regs = [];
if (fs.existsSync(REG_DB)) {
  try { regs = JSON.parse(fs.readFileSync(REG_DB, "utf8")); }
  catch (e) { const bad = REG_DB + ".bad-" + Date.now(); fs.copyFileSync(REG_DB, bad); console.error("报名数据读不出来，已备份到", bad, e.message); }
}
function saveRegs(next) {                                                       // 先落盘再改内存：写失败就不会假装收到了
  const tmp = REG_DB + ".tmp"; fs.writeFileSync(tmp, JSON.stringify(next, null, 1), { mode: 0o600 }); fs.renameSync(tmp, REG_DB); regs = next;
}

/* ---- 限流（内存里记，重启清零） ---- */
const hits = new Map();
function limited(key, max, ms) {
  const now = Date.now(), a = (hits.get(key) || []).filter((t) => now - t < ms);
  if (a.length >= max) { hits.set(key, a); return true; }
  a.push(now); hits.set(key, a); return false;
}
setInterval(() => { const now = Date.now(); for (const [k, a] of hits) if (!a.some((t) => now - t < 3600e3)) hits.delete(k); }, 600e3).unref();
const ipOf = (req) => String(req.headers["cf-connecting-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0] || req.socket.remoteAddress || "").trim();

/* ---- 小工具 ---- */
const send = (res, code, body, type = "application/json; charset=utf-8", extra = {}) => {
  res.writeHead(code, { "Content-Type": type, "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "default-src 'none'; img-src 'self'", "Cache-Control": "no-store", ...extra });
  res.end(typeof body === "string" || Buffer.isBuffer(body) ? body : JSON.stringify(body));
};
const fail = (res, code, msg) => send(res, code, { ok: false, error: msg });
const clean = (s, n) => String(s ?? "").replace(/[\u0000-\u001f\u007f<>]/g, " ").replace(/\s+/g, " ").trim().slice(0, n);
function kind(b) {
  if (b.length > 12 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return ["jpg", "image/jpeg"];
  if (b.length > 12 && b.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) return ["png", "image/png"];
  if (b.length > 12 && b.subarray(0, 4).toString() === "RIFF" && b.subarray(8, 12).toString() === "WEBP") return ["webp", "image/webp"];
  return null;
}
function readBody(req, max) {
  return new Promise((resolve, reject) => {
    const len = +req.headers["content-length"] || 0;
    if (len > max) { req.resume(); return reject(Object.assign(new Error("太大"), { code: 413 })); }
    const parts = []; let n = 0;
    req.on("data", (c) => { n += c.length; if (n > max) { req.destroy(); reject(Object.assign(new Error("太大"), { code: 413 })); } else parts.push(c); });
    req.on("end", () => resolve(Buffer.concat(parts)));
    req.on("error", reject);
  });
}
const adminRow = (r) => ({ id: r.id, ts: r.ts, zh: r.zh, en: r.en, email: r.email, category: r.category, region: r.region, by: r.by, show: r.show, ext: r.ext, size: r.size, sent: !!r.sent });

/* ---- 接口 ---- */
async function submit(req, res) {
  const ip = ipOf(req);
  if (limited("s:" + ip, 8, 3600e3)) return fail(res, 429, "提交太频繁，请一小时后再试");
  if (items.filter((r) => !r.sent).length >= MAX_UNSENT) return fail(res, 503, "现在投稿的人太多了，请稍后再来");
  let buf;
  try { buf = await readBody(req, MAX_BODY); } catch (e) { return fail(res, e.code || 400, "图片太大（单张不超过 4 MB）"); }
  let fd;
  try { fd = await new Request("http://x/", { method: "POST", headers: { "content-type": req.headers["content-type"] || "" }, body: buf }).formData(); }
  catch { return fail(res, 400, "表单格式不对"); }
  if (clean(fd.get("website"), 20)) return send(res, 200, { ok: true, id: "x" });          // 蜜罐：机器人才会填，假装成功
  const zh = clean(fd.get("zh"), 24), en = clean(fd.get("en"), 64), email = clean(fd.get("email"), 120), by = clean(fd.get("by"), 24);
  const category = String(fd.get("category") || ""), region = String(fd.get("region") || "");
  if (!zh) return fail(res, 400, "请填写图片的中文名");
  if (!en) return fail(res, 400, "请填写图片的英文名");
  if (!CATS.includes(category)) return fail(res, 400, "请选择图片的类别");
  if (!REGIONS.includes(region)) return fail(res, 400, "请选择图片对应的地区");
  if (!MAIL.test(email)) return fail(res, 400, "请填写正确的邮箱，仅主办方可见");
  if (fd.get("rights") !== "on" || fd.get("ai") !== "on") return fail(res, 400, "请先勾选声明");
  const file = fd.get("image");
  if (!file || typeof file === "string" || !file.size) return fail(res, 400, "请选择一张图片");
  if (file.size > MAX_IMG) return fail(res, 413, "图片太大（单张不超过 4 MB）");
  const bytes = Buffer.from(await file.arrayBuffer()), k = kind(bytes);
  if (!k) return fail(res, 400, "只收 JPG、PNG、WebP 图片");
  const id = crypto.randomBytes(9).toString("base64url");
  fs.writeFileSync(path.join(DATA, "img", id + "." + k[0]), bytes);
  items.push({ id, zh, en, email, category, region, by, show: fd.get("show") === "on", sent: false, ext: k[0], mime: k[1], size: bytes.length, ts: new Date().toISOString(), ip: sha(ip).toString("hex").slice(0, 12) });
  await save();
  console.log(new Date().toISOString(), "投稿", id, zh);
  send(res, 200, { ok: true, id });
}

/* 参赛报名：JSON，字段和 register.html 的表单一致。组别、赛道的名称要和飞书「选手报名」表的选项保持一致 */
const GROUPS = { long: "长片组", short: "短片组", series: "AI剧集组" }, TRACKS = { 1: "赛道一：中餐", 2: "赛道二：春节", 3: "赛道三：回家" };
async function register(req, res) {
  const ip = ipOf(req);
  if (limited("r:" + ip, 20, 3600e3)) return fail(res, 429, "提交太频繁，请一小时后再试");
  if (regs.filter((r) => !r.sent).length >= MAX_REG) return fail(res, 503, "现在报名的人太多了，请稍后再来");
  if (!/^application\/json\b/i.test(req.headers["content-type"] || "")) return fail(res, 415, "表单格式不对");
  let b;
  try { b = JSON.parse((await readBody(req, 20000)).toString("utf8")); } catch (e) { return fail(res, e.code === 413 ? 413 : 400, "表单格式不对"); }
  if (!b || typeof b !== "object") return fail(res, 400, "表单格式不对");
  if (clean(b.website, 20)) return send(res, 200, { ok: true, id: "x" });       // 蜜罐
  const group = Object.hasOwn(GROUPS, String(b.group)) ? GROUPS[b.group] : "", track = Object.hasOwn(TRACKS, String(b.track)) ? TRACKS[b.track] : "";
  const link = String(b.link ?? "").trim();
  const intro = String(b.intro ?? "").replace(/\r\n?/g, "\n").replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, " ").trim().slice(0, 300);
  const row = { group, track, title: clean(b.title, 40), link, intro, tools: clean(b.tools, 200), author: clean(b.author, 60), email: clean(b.email, 120) };
  if (!group) return fail(res, 400, "请选择一个组别");
  if (!track) return fail(res, 400, "请选择一条赛道");
  if (!row.title) return fail(res, 400, "请填写作品名称");
  if (!/^https?:\/\/[^\s<>"]+$/i.test(link) || link.length > 500) return fail(res, 400, "链接需要以 https:// 或 http:// 开头");
  if (!intro) return fail(res, 400, "请写一段作品简介");
  if (!row.author) return fail(res, 400, "请填写作者或团队名称");
  if (!MAIL.test(row.email)) return fail(res, 400, "邮箱格式不对，请检查一下");
  if (b.agree !== "on") return fail(res, 400, "需要先勾选这一项");
  const sum = sha(JSON.stringify(row)).toString("hex"), same = regs.find((r) => r.sum === sum);
  if (same) return send(res, 200, { ok: true, id: same.id });                   // 网络不好重复点了提交：内容一模一样就只留一条
  const id = crypto.randomBytes(9).toString("base64url");
  saveRegs([...regs, { id, ...row, sum, sent: false, ts: new Date().toISOString(), ip: sha(ip).toString("hex").slice(0, 12) }]);
  console.log(new Date().toISOString(), "报名", id);
  send(res, 200, { ok: true, id });
}

async function admin(req, res, url) {
  const ip = ipOf(req);
  const recent = (key, ms) => (hits.get(key) || []).filter((t) => Date.now() - t < ms).length;
  if (limited("a:" + ip, 240, 600e3) || recent("bad:" + ip, 600e3) >= 10) return fail(res, 429, "试得太多了，十分钟后再来");   // 口令错 10 次就锁十分钟（对的也进不来）
  if (!isAdmin(req)) { limited("bad:" + ip, 1e9, 600e3); return fail(res, 401, "口令不对"); }
  const sub = url.pathname.slice((API + "/admin/").length);
  if (sub === "list" && req.method === "GET")                                   // 按提交先后排；?unsent=1 只要还没转进飞书的
    return send(res, 200, { ok: true, items: items.filter((r) => url.searchParams.get("unsent") !== "1" || !r.sent).sort((a, b) => a.ts.localeCompare(b.ts)).map(adminRow) });
  if (sub.startsWith("img/") && req.method === "GET") {
    const r = items.find((x) => x.id === sub.slice(4));
    if (!r) return fail(res, 404, "没有这张图");
    return send(res, 200, fs.readFileSync(path.join(DATA, "img", r.id + "." + r.ext)), r.mime);
  }
  if (sub === "sent" && req.method === "POST") {                                // 脚本把图转进飞书后回报：{ids:[...]}
    let body; try { body = JSON.parse((await readBody(req, 20000)).toString("utf8")); } catch { return fail(res, 400, "格式不对"); }
    let n = 0; for (const r of items) if ((body.ids || []).includes(r.id) && !r.sent) { r.sent = true; n++; }
    await save();
    return send(res, 200, { ok: true, marked: n });
  }
  if (sub === "delete" && req.method === "POST") {                              // 选手要求删除、或清理测试投稿：{ids:[...]}，图和记录一起删
    let body; try { body = JSON.parse((await readBody(req, 20000)).toString("utf8")); } catch { return fail(res, 400, "格式不对"); }
    const gone = items.filter((r) => (body.ids || []).includes(r.id));
    for (const r of gone) { try { fs.unlinkSync(path.join(DATA, "img", r.id + "." + r.ext)); } catch {} }
    items = items.filter((r) => !gone.includes(r));
    await save();
    return send(res, 200, { ok: true, deleted: gone.length });
  }
  /* 报名：reg/list、reg/sent、reg/delete，用法和上面图片的一样 */
  if (sub === "reg/list" && req.method === "GET")
    return send(res, 200, { ok: true, items: regs.filter((r) => url.searchParams.get("unsent") !== "1" || !r.sent).map(({ sum, ip, ...r }) => r) });
  if ((sub === "reg/sent" || sub === "reg/delete") && req.method === "POST") {
    let body; try { body = JSON.parse((await readBody(req, 200000)).toString("utf8")); } catch { return fail(res, 400, "格式不对"); }
    const ids = new Set(body.ids || []), del = sub === "reg/delete", hit = regs.filter((r) => ids.has(r.id) && (del || !r.sent));
    saveRegs(del ? regs.filter((r) => !ids.has(r.id)) : regs.map((r) => (ids.has(r.id) ? { ...r, sent: true } : r)));
    return send(res, 200, { ok: true, [del ? "deleted" : "marked"]: hit.length });
  }
  fail(res, 404, "没有这个接口");
}

/* ---- 本机调试时顺便托管网站文件（线上由 nginx 托管，不开这个） ---- */
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".mp4": "video/mp4" };
function serveStatic(req, res, url) {
  let p = decodeURIComponent(url.pathname.slice(BASE.length)) || "/";
  if (p.endsWith("/")) p += "index.html";
  const f = path.join(STATIC, path.normalize(p));
  if (!f.startsWith(STATIC) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return send(res, 404, "not found", "text/plain");
  res.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream", "Cache-Control": "no-cache" });
  fs.createReadStream(f).pipe(res);
}

http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, "http://x");
    if (url.pathname === API + "/health") return send(res, 200, { ok: true });
    if (url.pathname === API + "/submit" && req.method === "POST") return await submit(req, res);
    if (url.pathname === API + "/register" && req.method === "POST") return await register(req, res);
    if (url.pathname.startsWith(API + "/admin/")) return await admin(req, res, url);
    if (STATIC && (url.pathname === BASE || url.pathname.startsWith(BASE + "/"))) return serveStatic(req, res, url);
    fail(res, 404, "没有这个接口");
  } catch (e) {
    console.error(new Date().toISOString(), "出错", e);
    if (!res.headersSent) fail(res, 500, "服务出错了"); else res.end();
  }
}).listen(PORT, "127.0.0.1", () => console.log(`收图服务已启动 http://127.0.0.1:${PORT}${API}  数据在 ${DATA}  审核口令在 ${TOKEN_FILE}`));
