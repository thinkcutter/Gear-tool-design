# 维护约定

## 螺纹页同时发布到两个网站（用户要求：更新时两边都更新）

螺纹页有两份：
- 本仓库 `thread.html`（齿轮刀具网站里的“螺纹”页，保留）；
- 独立网站 `thinkcutter/thread-tool`（GitHub Pages：https://thinkcutter.github.io/thread-tool/）。

独立网站的文件全部由 `tools/build_thread_site.py` 从本仓库生成，不要直接改 thread-tool 仓库。
只要改动了 `thread.html`、`thread-std.js`、`terms.js`、`index.html`（成形刀标签嵌入它）或 `icons/thread-*.png`，提交本仓库后还要：

    python3 tools/build_thread_site.py <thread-tool 本地目录>
    python3 tools/build_thread_site.py <thread-tool 本地目录> --check   # 应输出“已同步”
    # 在 thread-tool 目录提交并推送

生成脚本会去掉“返回铣刀计算”链接、把成形刀嵌入页改为 form-tool.html、按内容哈希生成离线缓存版本号；
若来源文件里它要替换的那几处文字变了，脚本会报错停止，按提示改脚本即可。
