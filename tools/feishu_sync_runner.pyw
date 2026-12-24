import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.environ.get("HQ_ADMIN_TOKEN"):
    tok = subprocess.check_output(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "100.126.175.113", "cat ~/Sites/hongqiao-api/data/admin-token.txt"],
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).strip()
    os.environ["HQ_ADMIN_TOKEN"] = tok

sys.path.insert(0, HERE)
import feishu_inbox
feishu_inbox.main()
