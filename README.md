# 庭序 · 现代乡宅

[在线展示](https://liley2333.github.io/20270101-tingxu-house/) · [分层模型](https://liley2333.github.io/20270101-tingxu-house/#model) · [360° 环视](https://liley2333.github.io/20270101-tingxu-house/#visit) · [项目下载](https://liley2333.github.io/20270101-tingxu-house/#files)

300 平方米假设宅地上的住宅与庭院概念设计。含地下室、三层地上空间与向阳露台。供空间讨论，不能直接用于施工。

- drawings 包含 CAD 总图、A3 图纸、汇报册与图纸预览。
- media 包含室内外效果图、36 张全景与 11 组 AI 写实对照图、轴测图、漫游视频和浏览程序。
- model 包含可编辑 Blender 工程。
- source 包含生成脚本与说明。

网页使用本地 Three.js，MIT 许可见 [THREE-LICENSE](media/THREE-LICENSE.txt)。

## 互动看房 R02
从 [南院](https://liley2333.github.io/20270101-tingxu-house/?room=p1#visit) 起步。可用地面箭头、房间列表、带朝向的楼层地图和返回键探索 36 个全景点。分享地址中的 room 参数可直达对应机位。地图按原方案绘制，二层家庭厅只允许地图跳转。11 组原图与 AI 材质效果仅供概念比较。

全景由原始 Blender 模型渲染。通过 source/rooms.py 维护机位，用 Blender 从项目根目录执行 blender -b model/Courtyard.blend -P source/render_tour.py -- 渲染新增机位，依次运行 source/tour_data.py、source/tour_assets.py 和 source/files_web.py 生成地图、压缩图和下载索引。需要 Python 3 与 FFmpeg。网页浏览无需安装这些工具。
