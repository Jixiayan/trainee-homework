# 第 2 周 · Python 入门

截止：2026-12-16 23:59（北京时间）

## 要交什么

一个 Python 脚本：读一个 JSON 通讯录文件，按部门统计人数后打印出来。

- 脚本和你用来测试的 JSON 文件都放在这里
- 在下面贴一次运行的输出

## 我的说明

这周写了个 `count_dept.py`，读通讯录 JSON，按 `department` 字段数人数。测试用的 `contacts.json` 也放在这个文件夹里，里面是我瞎编的 8 个人，部门有技术部、市场部、行政部和财务部。

用法：`python count_dept.py 通讯录.json`，不写文件名就默认读同目录下的 `contacts.json`。统计结果按部门在文件里第一次出现的顺序打印，最后再打一行总人数。

在 week02 目录下跑的结果：

```bash
$ python count_dept.py contacts.json
按部门统计：
  技术部：3 人
  市场部：2 人
  行政部：2 人
  财务部：1 人
一共 8 人
```

写的时候卡了几个地方：

- 一开始写成 `json.loads(f)`，直接把文件对象丢进去了，报 `TypeError: the JSON object must be str, bytes or bytearray, not TextIOWrapper`。`loads` 接的是字符串，读文件得用 `json.load(f)`。
- 计数那里最开始写 `counts[dept] += 1`，第一个部门就 `KeyError: '技术部'`，因为字典里还没这个键。改成 `counts[dept] = counts.get(dept, 0) + 1` 就正常了。
- 手写 JSON 的时候差点全用单引号，后来想起来 JSON 的键和字符串值都得用双引号，不然 `json.load` 会报错。
- `open` 里加了 `encoding="utf-8"`。部门名是中文，我这边默认就是 UTF-8，但写上更保险，换台电脑跑不至于乱码。
