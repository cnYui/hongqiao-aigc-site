window.SITE = {
  registerUrl: "register.html", // 报名入口；用外部表单（飞书、问卷等）时换成它的网址
  submitApi: "",     // 报名表单的接收地址（POST JSON）。留空时只校验，不会发送
  email: "contact@example.com",
  api: "auto",       // 收图服务（只收投稿，不审核）："auto" = 网站所在地址下的 ./api；留空或双击打开本地文件时不连接。见 server/README.md
};
