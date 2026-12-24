"""把网站收到的选手投稿，按提交先后转进飞书多维表格「虹桥黑客松 · 选手投稿图片」。
每张图一条记录：图片、中文名、英文名、邮箱、提交时间、类别、地区、署名、同意署名展示、投稿编号，“入选”框留给主办方勾。
可以反复运行：只转还没转过的（服务器上 sent=false 的），转完回报服务器标记；中途断了再跑会接着传没传完的图。

用法：
  set HQ_ADMIN_TOKEN=<取件口令>        # 口令在服务器 ~/Sites/hongqiao-api/data/admin-token.txt
  python tools/feishu_inbox.py
可选：HQ_API（默认 https://aaccx.pw/hongqiao/api）、HQ_BASE / HQ_TABLE（飞书表，默认就是下面这张）。
需要本机装好 lark-cli 并登录过（lark-cli auth login），用的是你自己的身份。
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.request
from datetime import datetime, timezone, timedelta

API = os.environ.get("HQ_API", "https://aaccx.pw/hongqiao/api").rstrip("/")
BASE = os.environ.get("HQ_BASE", "Op3sbNKs1aNgoxsMn1Bc5V3TnAc")
TABLE = os.environ.get("HQ_TABLE", "tblw6v0oglUyhcFF")
TOKEN = os.environ.get("HQ_ADMIN_TOKEN", "").strip()
LARK = shutil.which("lark-cli.cmd") or shutil.which("lark-cli")
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "feishu_inbox_state.json")          # {投稿编号: {"record": 记录ID, "uploaded": 是否传完图}}
CN = timezone(timedelta(hours=8))
FIELDS = ["中文名", "英文名", "邮箱", "提交时间", "类别", "地区", "署名", "同意署名展示", "入选", "投稿编号"]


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


def main():
    if not TOKEN:
        sys.exit("请先设置环境变量 HQ_ADMIN_TOKEN（取件口令）")
    if not LARK:
        sys.exit("没找到 lark-cli，请先安装并登录")
    items = http("/admin/list?unsent=1")["items"]
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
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
            json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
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
                json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)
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
