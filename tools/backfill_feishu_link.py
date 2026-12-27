#!/usr/bin/env python3
"""把真实 GitHub 链接回填到飞书文档（推送成功后运行）。

用法：
    python tools/backfill_feishu_link.py
    python tools/backfill_feishu_link.py --url https://github.com/<owner>/research-skills-library

默认从 ../资料库/github_repo_url.json 读取 push_to_github.py 写入并经 API 核实的链接。
逐条用 str_replace 定点替换占位文字，不做整篇覆盖，避免破坏其他内容。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT_PATH = os.path.join(os.path.dirname(REPO_DIR), "资料库", "github_repo_url.json")
DOC = "SkoRdJ2Znoqr64xjfXncOcz3nD8"

REPLACEMENTS = [
    ("待授权后补齐（当前未填写，不伪造地址）", None),
    ("链接位：待 GitHub 连接器授权后补齐（见第六章）", None),
    ("本地仓库已建并提交，推送待授权", "已推送到 GitHub，链接见第六章"),
    ("需先完成连接器授权或提供 token，再推送并回填", "已关闭：仓库已推送，链接已回填本文档"),
    ("网络通、账号线索已核实：本机已有仓库指向 123Jinfeiyu，GitHub 公开 API 核实该账号存在，目标仓库目前 404 尚未创建；缺的是写权限：gh CLI 未安装、SSH 公钥未授权、无令牌，GitHub 连接器推荐卡片已展示等待授权",
     "已关闭：通过具备 repo 权限的令牌完成创建与推送，写入权限已具备"),
    ("已备好一键工具：先运行 tools/push_to_github.py（校验令牌、建仓、push main、API 回查、写出真实链接），再运行 tools/backfill_feishu_link.py（str_replace 回填本表、第一章清单与第八章缺口）",
     "已完成：创建仓库 → push main → API 回查 → str_replace 回填真实链接"),
]


def lark_cli():
    """定位 lark-cli：优先 PATH，Windows 下退回 node + run.js 入口。"""
    exe = shutil.which("lark-cli")
    if exe and exe.lower().endswith((".exe", ".cmd", ".bat")):
        return [exe]
    base = os.path.expanduser("~/.workbuddy/binaries/node/cli-connector-packages")
    run_js = os.path.join(base, "node_modules", "@larksuite", "cli", "scripts", "run.js")
    node = shutil.which("node") or os.path.expanduser(
        "~/.workbuddy/binaries/node/versions/22.22.2-6/node.exe")
    return [node, run_js]


def str_replace(pattern, content, doc=DOC):
    cmd = lark_cli() + ["docs", "+update", "--doc", doc, "--command", "str_replace",
                        "--pattern", pattern, "--content", content, "--as", "user", "--format", "json"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=REPO_DIR)
    ok = r.returncode == 0
    print(("OK  " if ok else "FAIL") + "  " + pattern[:48])
    if not ok:
        print("     " + (r.stderr or r.stdout).strip()[:300])
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="")
    ap.add_argument("--doc", default=DOC)
    a = ap.parse_args()
    url = a.url
    if not url and os.path.exists(RESULT_PATH):
        with open(RESULT_PATH, encoding="utf-8") as f:
            url = json.load(f).get("html_url", "")
    if not url or url == "None":
        print("未找到真实链接：请先运行 push_to_github.py，或用 --url 传入。")
        return 2
    print("回填链接：" + url)
    fails = 0
    for pattern, content in REPLACEMENTS:
        if not str_replace(pattern, content if content is not None else url, a.doc):
            fails += 1
    print("完成，失败 %d 处。" % fails)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
