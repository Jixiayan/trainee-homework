# 第 4 周 · 阶段一结业项目

截止：2026-12-29 23:59（北京时间）

## 要交什么

待办清单服务，要求见[课程页](https://minrit.github.io/trainee-2027/)「阶段一验收」：

- 用 Python 写，数据存 SQLite
- `GET /todos`、`POST /todos`、`GET /todos?q=关键词`
- 这个文件夹里的 README 要写清楚从零开始怎么跑起来，并附 curl 调用示例
- 至少 5 次能看懂在改什么的提交

## 从零开始怎么跑起来

**环境只要 Python 3**（我用的是 3.13.14）。服务只用了标准库 `http.server` 和 `sqlite3`，不需要 `pip install` 任何第三方包，也不用装数据库软件。

1. 克隆作业仓库，进入 `week04/`：

   ```bash
   git clone https://github.com/Jixiayan/trainee-homework.git
   cd trainee-homework/week04
   ```

2. 启动服务：

   ```bash
   python app.py
   ```

   正常会看到：

   ```text
   待办清单服务已启动：http://127.0.0.1:8000/todos
   按 Ctrl+C 停止服务
   ```

   首次启动会自动在 `week04/todos.db` 建表；数据库文件已经被 `.gitignore` 忽略，不会传到 GitHub，但停掉服务再启动，里面的数据还在。

   可选参数：`python app.py --port 8080` 换端口；`--db 路径` 换数据库文件；在 WSL2 里想让 Windows 侧的浏览器/curl 访问，可以加 `--host 0.0.0.0`，然后用 WSL 的 IP 访问。

3. 另开一个终端，照着下面的 curl 示例调用；要停服务就在运行服务的终端按 `Ctrl+C`。

> Windows PowerShell 里请把下面命令的 `curl` 改成 `curl.exe`：PowerShell 的 `curl` 是 `Invoke-WebRequest` 的别名，参数不一样。Git Bash / WSL / macOS / Linux 直接用 `curl` 即可。

## 接口说明

| 方法与路径 | 说明 | 成功 | 失败 |
| --- | --- | --- | --- |
| `GET /todos` | 返回全部待办（JSON 数组，按 id 升序） | `200` | — |
| `POST /todos` | 新增一条，请求体为 JSON 对象，必填 `title`（非空字符串），可选 `completed`（布尔值，默认 `false`） | `201`，返回新建的待办对象 | 请求体不是合法 JSON / 缺 `title` / 字段类型不对 → `400` |
| `GET /todos?q=关键词` | 按标题模糊匹配关键词 | `200`，返回匹配的 JSON 数组 | 没有匹配结果 → `404`；`q` 为空或带未知参数 → `400` |
| `GET /todos/<id>` | 按编号查单条（附加，方便演示 404） | `200`，返回待办对象 | 编号不存在 → `404` |

每条待办的 JSON 格式：

```json
{"id": 1, "title": "复习 SQL 分组查询", "completed": false, "created_at": "2026-12-29T09:31:48Z"}
```

`created_at` 是 UTC 时间（`Z` 结尾）。所有错误响应都是 `{"error": "原因"}`。不支持的请求方法返回 `405`，未知路径返回 `404`。

## curl 调用示例

示例都加了 `-i`，方便连状态码和响应头一起看到。先启动服务再执行。

1. 查全部待办：

   ```bash
   curl -i http://127.0.0.1:8000/todos
   ```

   ```text
   HTTP/1.0 200 OK
   Content-Type: application/json; charset=utf-8

   []
   ```

2. 新增一条待办（`title` 必填，`completed` 可省略）：

   ```bash
   curl -i -X POST http://127.0.0.1:8000/todos \
     -H "Content-Type: application/json" \
     -d '{"title": "复习 SQL 分组查询"}'
   ```

   ```text
   HTTP/1.0 201 Created
   Content-Type: application/json; charset=utf-8

   {"id": 1, "title": "复习 SQL 分组查询", "completed": false, "created_at": "2026-12-29T09:31:48Z"}
   ```

   也可以直接标记已完成：

   ```bash
   curl -i -X POST http://127.0.0.1:8000/todos \
     -H "Content-Type: application/json" \
     -d '{"title": "买牛奶", "completed": true}'
   ```

3. 按关键词搜索（`-G --data-urlencode` 会自动给中文做 URL 编码）：

   ```bash
   curl -i -G http://127.0.0.1:8000/todos --data-urlencode "q=SQL"
   ```

   ```text
   HTTP/1.0 200 OK
   Content-Type: application/json; charset=utf-8

   [{"id": 1, "title": "复习 SQL 分组查询", "completed": false, "created_at": "2026-12-29T09:31:48Z"}]
   ```

   关键词查不到时按题目要求返回 `404`：

   ```bash
   curl -i -G http://127.0.0.1:8000/todos --data-urlencode "q=不存在"
   ```

   ```text
   HTTP/1.0 404 Not Found

   {"error": "没有找到包含「不存在」的待办"}
   ```

4. 按编号查单条 / 查不存在的编号：

   ```bash
   curl -i http://127.0.0.1:8000/todos/1
   curl -i http://127.0.0.1:8000/todos/999
   ```

5. 请求格式不对返回 `400`：

   ```bash
   curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{不是合法 json'
   curl -i -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{}'
   curl -i "http://127.0.0.1:8000/todos?q="
   ```

   ```text
   HTTP/1.0 400 Bad Request

   {"error": "字段 title 必须是非空字符串"}
   ```

## 自测

服务开着的时候，在另一个终端跑（不用装 pytest）：

```bash
python test_api.py
```

会依次测新增、查全部、按 id 查、按关键词查、400/404 等 11 个用例，输出 `结果：11/11 通过`。

验证持久化：先 `POST` 几条 → `Ctrl+C` 停服务 → 再 `python app.py` 启动 → `curl -i http://127.0.0.1:8000/todos`，之前的数据还在。我实际跑了一遍，重启前后都是那几条；`todos.db` 用 `sqlite3` 打开能看到 `todos` 表。

## 我的说明

这周用 Python 标准库写了个待办清单服务，分成三个文件：

- `db.py`：数据层，负责 SQLite 建表和读写。表 `todos` 有 `id`（自增主键）、`title`、`completed`（0/1）、`created_at` 四个字段；所有 SQL 都用 `?` 参数化查询。
- `app.py`：HTTP 层，用 `ThreadingHTTPServer` + `BaseHTTPRequestHandler` 处理 `GET /todos`、`POST /todos`、`GET /todos?q=`、`GET /todos/<id>`，统一用 `send_json()` 返回 UTF-8 JSON，中文不转义。
- `test_api.py`：不依赖第三方包的冒烟测试脚本。

提交是分 6 次做的，每次只干一件事，方便看改动：先建数据层和 `.gitignore`，再搭 HTTP 服务实现 `GET /todos`，接着加 `POST /todos` 和 `400` 校验，然后加 `q` 过滤和 `404`，再加测试脚本，最后补 README。

写的时候遇到的问题：

- `with sqlite3.connect(path) as conn` 只会帮你 `commit`/`rollback`，**不会关闭连接**。我在 Windows 上删测试用的 `.db` 文件时报 `PermissionError: [WinError 32] 另一个程序正在使用此文件`，查了一下才发现连接还开着。后来自己用 `@contextmanager` 包了一层 `connect()`，在 `finally` 里 `conn.close()`，顺便把提交和回滚也放进去。
- `POST` 读取请求体必须按 `Content-Length` 读指定字节数，不能直接 `rfile.read()`，否则 HTTP/1.1 下连接不会自己结束；也顺手加了 1 MB 的长度上限，防止超大请求。
- 搜索直接拼 `LIKE '%' + keyword + '%'` 有两个坑：用户输入 `%` 或 `_` 会被 SQL 当成通配符，输入引号还可能改掉 SQL 结构。所以先转义 `%`、`_`、反斜杠，再用 `ESCAPE '\'`，配合 `?` 占位符传参。
- 中文关键词在 curl 里直接拼容易出乱码，用 `curl -G --data-urlencode "q=关键词"` 让 curl 编码，服务端 `parse_qs` 会自动解回来。
- 关于 `GET /todos?q=关键词` 查不到返回 `404`：一般 REST 接口更常见的是返回 `200` 加空数组，但课程要求写了「查不到时返回 `404`」，所以这里按题目要求返回 `404` 和一段 `{"error": ...}`。
