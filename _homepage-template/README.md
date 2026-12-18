# 个人主页模板

双击 preview/index.html 查看本地页面。修改内容后双击 preview.cmd 重新生成并打开。需要 Python 和 markdown-it-py（如缺失可运行 python -m pip install markdown-it-py）。

## 照片

将照片放到 photos，例如 `2026-12-18 北京.jpg`。文件名开头为日期，后面是地点或说明。支持 JPG、PNG、WebP、AVIF。build.py 中 featured 指定相册前四张及首页展示顺序，其余照片按日期倒序排列。图片会原样复制，请在发布前检查定位信息。

## 博客

在 posts 新建 UTF-8 文件，例如 `2026-12-18-first-post.md`。首行写标题，第一段用纯文本写摘要。可把同名封面 `2026-12-18-first-post.jpg` 放到 posts。最新三篇在首页重点展示。

```markdown
# 我的第一篇文章

这是首页显示的摘要。

## 正文

在这里写 Markdown。
```

## 模板

参考 https://wenhaochai.com/ 的排版独立实现。字体 Hanken Grotesk 的许可见 fonts/OFL.txt。build.py 从上级仓库读取头像和简历，从本目录的 bio.md 读取首页简介。Research 页面从上级仓库的 _pages/research.md 读取研究经历，从本目录的 publications.md 读取论文。preview 是生成目录，旧文章或照片删除后可能仍有副本，请勿将此目录直接公开。含公式的博客需安装 Pandoc。推送到 main 后，GitHub Actions 会在干净环境中构建并发布到 gh-pages。
