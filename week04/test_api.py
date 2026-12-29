"""接口冒烟测试：先运行 python app.py，再在另一个终端运行 python test_api.py。"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def request(base, method, path, body=None):
    """发一个 HTTP 请求，返回 (状态码, 解析后的 JSON)。"""
    if isinstance(body, dict):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    elif isinstance(body, str):
        data = body.encode("utf-8")
    else:
        data = None
    req = urllib.request.Request(base + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def check(name, result, expected_status, predicate=None):
    status, payload = result
    ok = status == expected_status and (predicate is None or predicate(payload))
    print(f"{'PASS' if ok else 'FAIL'} | {name} | {status} {json.dumps(payload, ensure_ascii=False)}")
    return ok


def main():
    parser = argparse.ArgumentParser(description="待办清单接口冒烟测试")
    parser.add_argument("--base", default="http://127.0.0.1:8000", help="服务地址")
    args = parser.parse_args()

    tag = f"smoke-{int(time.time())}"
    title = f"检查 {tag} 接口"
    results = []

    status, created = request(args.base, "POST", "/todos", {"title": title})
    results.append(check("POST /todos 新增一条", (status, created), 201,
                         lambda d: d["title"] == title and d["completed"] is False and d["id"] > 0))
    todo_id = created.get("id")

    results.append(check("GET /todos 返回列表", request(args.base, "GET", "/todos"), 200,
                         lambda d: isinstance(d, list) and any(t["id"] == todo_id for t in d)))

    results.append(check("GET /todos/<id> 查单条", request(args.base, "GET", f"/todos/{todo_id}"), 200,
                         lambda d: d["title"] == title))
    results.append(check("GET /todos/999999 查不到", request(args.base, "GET", "/todos/999999"), 404))

    q = urllib.parse.quote(tag)
    results.append(check("GET /todos?q=关键词 命中", request(args.base, "GET", f"/todos?q={q}"), 200,
                         lambda d: len(d) >= 1 and all(tag in t["title"] for t in d)))
    results.append(check("GET /todos?q=不存在 返回 404",
                         request(args.base, "GET", "/todos?q=" + urllib.parse.quote("绝对不存在的关键词xyz")), 404))

    results.append(check("POST 非法 JSON 返回 400",
                         request(args.base, "POST", "/todos", "{不是合法 json"), 400))
    results.append(check("POST 缺少 title 返回 400",
                         request(args.base, "POST", "/todos", {}), 400))
    results.append(check("POST completed 类型错误返回 400",
                         request(args.base, "POST", "/todos", {"title": "x", "completed": "yes"}), 400))
    results.append(check("GET /todos?q= 空关键词返回 400",
                         request(args.base, "GET", "/todos?q="), 400))
    results.append(check("GET /unknown 未知路径返回 404",
                         request(args.base, "GET", "/unknown"), 404))

    print(f"\n结果：{sum(results)}/{len(results)} 通过")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
