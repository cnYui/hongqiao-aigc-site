"""把网站收到的选手投稿和参赛报名，按提交先后转进飞书多维表格「虹桥黑客松 · 选手投稿图片」：图片进「投稿图片」表，报名进「选手报名」表。
每张图一条记录：图片、中文名、英文名、邮箱、提交时间、类别、地区、署名、同意署名展示、投稿编号，“入选”框留给主办方勾。
可以反复运行：只转还没转过的（服务器上 sent=false 的），转完回报服务器标记；中途断了再跑会接着传没传完的图。

用法：
  set HQ_ADMIN_TOKEN=<取件口令>        # 口令在服务器 ~/Sites/hongqiao-api/data/admin-token.txt
  python tools/feishu_inbox.py
可选：HQ_API（默认 https://aaccx.pw/hongqiao/api）、HQ_BASE / HQ_TABLE / HQ_REG_TABLE（飞书表，默认就是下面这两张）、HQ_STATE（进度文件）。
需要本机装好 lark-cli 并登录过（lark-cli auth login），用的是你自己的身份。
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.error, urllib.request
from datetime import datetime, timezone, timedelta

API = os.environ.get("HQ_API", "https://aaccx.pw/hongqiao/api").rstrip("/")
BASE = os.environ.get("HQ_BASE", "Op3sbNKs1aNgoxsMn1Bc5V3TnAc")
TABLE = os.environ.get("HQ_TABLE", "tblw6v0oglUyhcFF")
REG_TABLE = os.environ.get("HQ_REG_TABLE", "tblLiyClCLnvZU0s")
TOKEN = os.environ.get("HQ_ADMIN_TOKEN", "").strip()
LARK = shutil.which("lark-cli.cmd") or shutil.which("lark-cli")
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.environ.get("HQ_STATE") or os.path.join(HERE, "feishu_inbox_state.json")          # 报名存成 {"reg:报名编号": {"record": 记录ID}}；图片是 {投稿编号: {"record": 记录ID, "uploaded": 是否传完图}}
CN = timezone(timedelta(hours=8))
FIELDS = ["中文名", "英文名", "邮箱", "提交时间", "类别", "地区", "署名", "同意署名展示", "入选", "投稿编号"]
REG_FIELDS = ["作品名称", "组别", "赛道", "作品链接", "作品简介", "AI 工具", "作者或团队", "邮箱", "提交时间", "报名编号"]


def cn_time(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(CN).strftime("%Y-%m-%d %H:%M:%S")


def plain(s):
    """选手写什么就存什么（飞书会原样保留反斜杠，不能转义）；只拆开 [文字](链接)，免得变成伪装链接。"""
    return s.replace("](", "] (") if s else None


def load_state():
    return json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}


def save_state(state):
    with open(STATE + ".tmp", "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)
    os.replace(STATE + ".tmp", STATE)


def http(path, data=None, raw=False):
    req = urllib.request.Request(API + path, data=data, headers={"X-Admin-Token": TOKEN, "Content-Type": "application/json", "User-Agent": "hq-inbox/1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    return body if raw else json.loads(body)


def lark(*args):
    env = dict(os.environ, LARKSUITE_CLI_NO_UPDATE_NOTIFIER="1", LARKSUITE_CLI_NO_SKILLS_NOTIFIER="1")
    r = subprocess.run([LARK, "base", *args, "--as", "user"], capture_output=True, text=True, encoding="utf-8", env=env)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"ok": False, "raw": r.stdout[-400:], "err": r.stderr[-400:]}


def sync_regs():
    try:
        items = http("/admin/reg/list?unsent=1")["items"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print("服务器还没有报名接口，跳过")
            return
        raise
    print("待转进飞书的报名：", len(items))
    state = load_state()
    fresh = [r for r in items if "reg:" + r["id"] not in state]
    for k in range(0, len(fresh), 100):
        chunk = fresh[k:k + 100]
        rows = [[plain(r["title"]), r["group"], r["track"], r["link"], plain(r["intro"]), plain(r["tools"]), plain(r["author"]), plain(r["email"]), cn_time(r["ts"]), plain(r["id"])] for r in chunk]
        tmp = tempfile.mkdtemp(prefix="hq-reg-")
        try:
            with open(os.path.join(tmp, "batch.json"), "w", encoding="utf-8") as f:
                json.dump({"fields": REG_FIELDS, "rows": rows}, f, ensure_ascii=False)
            os.chdir(tmp)
            res = lark("+record-batch-create", "--base-token", BASE, "--table-id", REG_TABLE, "--json", "@batch.json")
        finally:
            os.chdir(HERE)
            shutil.rmtree(tmp, ignore_errors=True)
        ids = (res.get("data") or {}).get("record_id_list")
        if not ids or len(ids) != len(chunk):
            sys.exit("报名建记录失败：" + json.dumps(res, ensure_ascii=False)[:600])
        for r, rid in zip(chunk, ids):
            state["reg:" + r["id"]] = {"record": rid}
        save_state(state)
    if items:
        print("已标记报名：", http("/admin/reg/sent", json.dumps({"ids": [r["id"] for r in items]}).encode())["marked"])


def main():
    if not TOKEN:
        sys.exit("请先设置环境变量 HQ_ADMIN_TOKEN（取件口令）")
    if not LARK:
        sys.exit("没找到 lark-cli，请先安装并登录")
    failed = False
    for job in (sync_images, sync_regs):                          # 两件事互不影响：一边出错，另一边照常
        try:
            job()
        except (Exception, SystemExit) as e:
            failed = True
            print(job.__name__, "出错：", e, file=sys.stderr)
    if failed:
        sys.exit(1)


def sync_images():
    items = http("/admin/list?unsent=1")["items"]
    state = load_state()
    print("待转进飞书：", len(items))
    if not items:
        return
    tmp = tempfile.mkdtemp(prefix="hq-inbox-")
    try:
        # 1) 按提交先后建记录（先建的在前，飞书里的“序号”就是这个顺序）
        fresh = [r for r in items if r["id"] not in state]
        for k in range(0, len(fresh), 100):
            chunk = fresh[k:k + 100]
            rows = [[r["zh"], r["en"], r["email"], datetime.fromisoformat(r["ts"].replace("Z", "+00:00")).astimezone(CN).strftime("%Y-%m-%d %H:%M:%S"),
                     r["category"], r["region"], r["by"] or None, bool(r["show"]), False, r["id"]] for r in chunk]
            jp = os.path.join(tmp, "batch.json")
            json.dump({"fields": FIELDS, "rows": rows}, open(jp, "w", encoding="utf-8"), ensure_ascii=False)
            os.chdir(tmp)
            res = lark("+record-batch-create", "--base-token", BASE, "--table-id", TABLE, "--json", "@batch.json")
            ids = (res.get("data") or {}).get("record_id_list")
            if not ids or len(ids) != len(chunk):
                sys.exit("建记录失败：" + json.dumps(res, ensure_ascii=False)[:600])
            for r, rid in zip(chunk, ids):
                state[r["id"]] = {"record": rid, "uploaded": False}
            save_state(state)
        # 2) 传图
        done = []
        for r in items:
            st = state[r["id"]]
            if not st["uploaded"]:
                name = r["id"] + "." + r["ext"]
                open(os.path.join(tmp, name), "wb").write(http("/admin/img/" + r["id"], raw=True))
                os.chdir(tmp)
                res = lark("+record-upload-attachment", "--base-token", BASE, "--table-id", TABLE, "--record-id", st["record"], "--field-id", "图片", "--file", name)
                st["uploaded"] = bool(res.get("ok"))
                save_state(state)
                print(("ok  " if st["uploaded"] else "FAIL"), r["id"], r["zh"], "" if st["uploaded"] else json.dumps(res, ensure_ascii=False)[:300])
            if st["uploaded"]:
                done.append(r["id"])
        # 3) 回报服务器：这些已经在飞书里了
        if done:
            print("已标记：", http("/admin/sent", json.dumps({"ids": done}).encode())["marked"])
    finally:
        os.chdir(HERE)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
