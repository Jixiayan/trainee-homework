"""待办清单 HTTP 服务：只用 Python 标准库，不需要 pip 安装任何包。"""

import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import db


class TodoHandler(BaseHTTPRequestHandler):
    """处理 HTTP 请求的处理器；db_path 在 main() 启动时设置。"""

    db_path = db.DEFAULT_DB

    def send_json(self, status, data):
        """统一发送 JSON 响应，中文不转义，方便浏览器和 curl 直接看。"""
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        """读取请求体并解析成字典；长度不对或 JSON 不合法时返回 None。"""
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0 or length > 1024 * 1024:  # 最多 1 MB，避免超大请求
            return None
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/todos":
            params = parse_qs(parsed.query, keep_blank_values=True)
            unknown = set(params) - {"q"}
            if unknown:
                self.send_json(400, {"error": "不支持的查询参数：" + ", ".join(sorted(unknown))})
                return
            q_values = params.get("q")
            if q_values is not None:
                if len(q_values) != 1 or not q_values[0].strip():
                    self.send_json(400, {"error": "q 参数只能出现一次且不能为空"})
                    return
                keyword = q_values[0].strip()
                todos = db.search_todos(keyword, self.db_path)
                if not todos:
                    self.send_json(404, {"error": f"没有找到包含「{keyword}」的待办"})
                    return
                self.send_json(200, todos)
                return
            self.send_json(200, db.get_all_todos(self.db_path))
            return

        # GET /todos/<id>：方便按编号查单条，也用于演示 404
        match = re.fullmatch(r"/todos/(\d+)", path)
        if match:
            todo = db.get_todo(int(match.group(1)), self.db_path)
            if todo is None:
                self.send_json(404, {"error": "待办不存在"})
                return
            self.send_json(200, todo)
            return

        self.send_json(404, {"error": "路径不存在"})

    def do_PUT(self):
        self.send_json(405, {"error": "不支持的请求方法"})

    do_DELETE = do_PUT
    do_PATCH = do_PUT

    def do_POST(self):
        if urlparse(self.path).path != "/todos":
            self.send_json(404, {"error": "路径不存在"})
            return

        data = self.read_json_body()
        if data is None:
            self.send_json(400, {"error": "请求体必须是合法的 JSON 对象"})
            return
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            self.send_json(400, {"error": "字段 title 必须是非空字符串"})
            return
        completed = data.get("completed", False)
        if not isinstance(completed, bool):
            self.send_json(400, {"error": "字段 completed 必须是布尔值"})
            return

        todo = db.create_todo(title.strip(), completed, self.db_path)
        self.send_json(201, todo)

    def log_message(self, fmt, *args):
        """打印每条请求，方便调试。"""
        print(f"[{self.log_date_time_string()}] {fmt % args}", flush=True)


class TodoServer(ThreadingHTTPServer):
    allow_reuse_address = True  # 重启服务时不必等端口释放


def main():
    parser = argparse.ArgumentParser(description="待办清单服务")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    parser.add_argument("--port", type=int, default=8000, help="监听端口，默认 8000")
    parser.add_argument("--db", default=str(db.DEFAULT_DB), help="SQLite 文件路径")
    args = parser.parse_args()

    db.init_db(args.db)
    TodoHandler.db_path = args.db
    server = TodoServer((args.host, args.port), TodoHandler)
    print(f"待办清单服务已启动：http://{args.host}:{args.port}/todos", flush=True)
    print("按 Ctrl+C 停止服务", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
