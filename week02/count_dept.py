# 读一个 JSON 通讯录，按部门数人数
# 用法：python count_dept.py [通讯录.json]   不写文件名就默认读 contacts.json

import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "contacts.json"

with open(path, encoding="utf-8") as f:
    people = json.load(f)

counts = {}
for p in people:
    dept = p["department"]
    counts[dept] = counts.get(dept, 0) + 1

print("按部门统计：")
for dept, num in counts.items():
    print(f"  {dept}：{num} 人")
print(f"一共 {len(people)} 人")
