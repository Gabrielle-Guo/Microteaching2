# 部署方法（中文）

这是完整的网页课件和实时课堂系统，不是仅能播放的静态 PPT，也不是只显示假二维码的 HTML。

1. 解压，将文件及 `assets` 文件夹上传到你的 GitHub 仓库 `Gabrielle-Guo/Microteaching2` 根目录，注意保留原仓库中无关的文件。提交修改。
2. 打开 https://dashboard.render.com/ ，连接 GitHub，选择 New → Web Service，选中此仓库和包含代码的分支。
3. 选择 Python。Build Command 填 `pip install -r requirements.txt`，Start Command 填 `python server.py`。Environment Variables 添加 `TEACHER_PASSWORD`，值为你自己设置的强密码（不要上传到 GitHub）。Health Check Path 填 `/health`。短时间测试可以选择可用的免费实例。也可使用随附的 `render.yaml` 进行 Blueprint 部署。
4. 部署完成后打开 Render 提供的 HTTPS 网址（不是 GitHub Pages 的静态网址）。点击 Classroom setup，输入你设定的密码，创建课堂。第6页自动生成实际可扫描的二维码。请用另一台设备测试一次提交和互评。

学生：扫码 → 手机拖动/缩放海报元素 → Submit poster → 填组号和想强调的元素 → 提交 → View class posters & review → 选择另一组作品互评 → 返回编辑器修改并再次提交。

教师：前5页讲课，第6页扫码和实时作品墙，第7页互评及揭晓意图，第8页总结。支持翻页键、全屏、计时和英文备注。教师可点击海报放大、揭晓意图、下载PNG、删除作品、关闭/重新开放提交和删除课堂。

课前必须确认：真实手机能访问公网网址，提交后2秒左右作品出现，能提交互评并再次编辑。同一标签页再次提交会更新原作品。不要把真实姓名或隐私数据放入课堂链接。

注意：GitHub Pages 本身不能运行服务器代码；Render 免费服务可能休眠，重启/重新部署会丢失本地 SQLite 数据。上课前先打开网站、结束时下载需要保存的作品。每个课堂链接8小时有效，老师可以提前删除。公开发布前请核对原HKU海报素材的使用权限。

本地测试：安装 Python 3.10+，在本文件夹运行 `python3 -m pip install -r requirements.txt` 和 `python3 server.py`，打开 http://localhost:8000，密码见终端。Windows 可用 `py`。学生设备需要能访问教师电脑所在网络，正式课堂建议使用公网HTTPS。
