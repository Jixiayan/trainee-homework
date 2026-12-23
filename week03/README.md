# 第 3 周 · 网络、HTTP、JSON、SQL

截止：2026-12-23 23:59（北京时间）

## 要交什么

三张截图放在这里：

1. `curl -v` 请求一个网站的输出
2. 浏览器开发者工具「网络」面板里的一个请求（能看到请求头和状态码）
3. SQL 之母的闯关进度

## 我的说明

三张截图都是自己跑的，文件名按上面 1、2、3 的顺序对应：

- `1-curl-v.png`：cmd 里跑 `curl -v https://example.com -o NUL` 的输出。`>` 开头的是发出去的请求行和请求头（Host、User-Agent、Accept），`<` 开头的是服务器回来的响应头，第一行 `HTTP/1.1 200 OK` 就是状态码。
- `2-devtools-network.png`：在 Edge 里打开课程页，F12 打开开发者工具，切到「网络」面板再刷新页面，然后点列表里第一个请求 `trainee-2027/`。右边「标头」里常规下面就是状态代码 200 OK，再往下是请求标头（:authority、:method、:path、:scheme 这些）。
- `3-sqlmother.png`：SQL 之母从第 1 关「全表查询」一路做到第 30 关「开窗函数 - lag / lead」，截图是最后一关通过、显示 ✅ 正确的时候。基础语法、分组聚合、关联查询、子查询和几个开窗函数都做过一遍。

踩到的坑：

- 一开始直接在地址栏输的 `sqlmother.yupi.icu/learn/level1`，点「运行」报错 `Cannot read properties of undefined (reading 'exec')`。开 F12 看控制台是 wasm 没加载起来：`WebAssembly.instantiate(): expected magic word 00 61 73 6d, found 3c 21 44 4f`；网络面板里看到它去请求 `/learn/sql-wasm.wasm`，回来的其实是 index.html（内容开头是 `<!DO`）。页面是用相对路径 `./sql-wasm.wasm` 加载的，地址停在 `/learn/level1` 时会解析到 `/learn/` 下面去。从首页进去、再用页面上的「关卡」点进去就正常了。
- 网络面板里第一次看到的第一个请求是 304 Not Modified，因为浏览器有缓存。勾上「禁用缓存」再 Ctrl+F5 强制刷新，才变成 200 OK。
- 这个网站本身不保存闯关进度，也没让登录，关掉页面就从头算了，所以第三张只能截最后一关通过时的画面。
