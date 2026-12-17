#!/usr/bin/env bash
# 统计一个文件夹里有多少个 .txt 文件
# 用法：./count_txt.sh [文件夹]   不写文件夹就统计当前目录

dir="${1:-.}"

if [ ! -d "$dir" ]; then
  echo "找不到文件夹：$dir"
  exit 1
fi

count=$(find "$dir" -maxdepth 1 -type f -name "*.txt" | wc -l)
echo "$dir 里有 $count 个 .txt 文件"
