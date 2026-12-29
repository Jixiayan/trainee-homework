"""待办清单 HTTP 服务：只用 Python 标准库，不需要 pip 安装任何包。"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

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

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/todos":
            self.send_json(200, db.get_all_todos(self.db_path))
        else:
            self.send_json(404, {"error": "路径不存在"})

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
