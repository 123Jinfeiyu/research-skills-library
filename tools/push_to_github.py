#!/usr/bin/env python3
"""把本仓库推送到 GitHub（凭据就绪后一条命令完成）。

用法：
    python tools/push_to_github.py --token <GitHub PAT>
或：
    set GITHUB_TOKEN=<GitHub PAT> && python tools/push_to_github.py

参数：
    --token    具备 repo 权限的 Personal Access Token；也可用环境变量 GITHUB_TOKEN / GH_TOKEN
    --owner    仓库归属（默认取令牌所属账号；本机已知账号 123Jinfeiyu）
    --repo     仓库名（默认 research-skills-library）
    --private  建为私有仓库（默认公开）

流程：校验令牌 → 查/建远端仓库 → 配置 origin → push main → 回查 API 确认 →
把真实链接写入 ../资料库/github_repo_url.json 供链接回填脚本使用。
令牌只用于本次进程内的 HTTP 头与推送，不写入任何配置文件、不落盘、不打印。
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT_PATH = os.path.join(os.path.dirname(REPO_DIR), "资料库", "github_repo_url.json")
API = "https://api.github.com"


def api(method, path, token, payload=None):
    data = None
    headers = {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "workbuddy-research-skills-push",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
            return r.status, (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8") or "{}")
    except Exception as e:
        return 0, {"message": str(e)}


def git(*args, env=None):
    return subprocess.run(["git", "-C", REPO_DIR, *args], capture_output=True,
                          text=True, encoding="utf-8", env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    ap.add_argument("--owner", default="")
    ap.add_argument("--repo", default="research-skills-library")
    ap.add_argument("--private", action="store_true")
    a = ap.parse_args()

    if not a.token:
        print("缺少令牌：请使用 --token 或设置环境变量 GITHUB_TOKEN（需 repo 权限）。")
        return 2

    code, me = api("GET", "/user", a.token)
    if code != 200:
        print("令牌校验失败：HTTP %s %s" % (code, me.get("message", "")))
        return 3
    login = me.get("login", "")
    owner = a.owner or login
    print("令牌所属账号：%s；目标仓库：%s/%s" % (login, owner, a.repo))

    code, repo = api("GET", "/repos/%s/%s" % (owner, a.repo), a.token)
    if code == 200:
        print("远端仓库已存在：%s" % repo.get("html_url"))
    elif code == 404:
        payload = {
            "name": a.repo,
            "description": "科研项目辅助 Skills 库：16 个科研技能 + 三层覆盖矩阵，衔接企业培训 Skills 与科研工作台搭建",
            "homepage": "",
            "private": a.private,
            "has_issues": True,
            "has_wiki": False,
            "has_projects": False,
        }
        path = "/user/repos" if owner == login else "/orgs/%s/repos" % owner
        code, repo = api("POST", path, a.token, payload)
        if code not in (201, 200):
            print("创建仓库失败：HTTP %s %s" % (code, repo.get("message", "")))
            return 4
        print("已创建仓库：%s" % repo.get("html_url"))
    else:
        print("查询仓库失败：HTTP %s %s" % (code, repo.get("message", "")))
        return 4

    remote = "https://github.com/%s/%s.git" % (owner, a.repo)
    r = git("remote", "get-url", "origin")
    if r.returncode == 0:
        git("remote", "set-url", "origin", remote)
    else:
        git("remote", "add", "origin", remote)
    git("branch", "-M", "main")

    # 令牌通过进程级 http.extraHeader 传入，不写进 .git/config，也不落盘
    basic = base64.b64encode(("x-access-token:" + a.token).encode()).decode()
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    r = git("-c", "http.https://github.com/.extraheader=AUTHORIZATION: Basic " + basic,
            "push", "-u", "origin", "main", env=env)
    if r.returncode != 0:
        print("推送失败：\n" + (r.stderr or r.stdout))
        return 5
    print("推送完成：\n" + (r.stderr or "").strip())

    code, check = api("GET", "/repos/%s/%s" % (owner, a.repo), a.token)
    html_url = check.get("html_url") if code == 200 else repo.get("html_url")
    out = {
        "ok": True,
        "html_url": html_url,
        "clone_url": check.get("clone_url") if code == 200 else remote,
        "owner": owner,
        "repo": a.repo,
        "default_branch": check.get("default_branch", "main") if code == 200 else "main",
        "verified_by_api": code == 200,
    }
    os.makedirs(os.path.dirname(RESULT_PATH), exist_ok=True)
    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("真实链接已写入：%s" % RESULT_PATH)
    print("REPO_URL=" + str(html_url))
    return 0


if __name__ == "__main__":
    sys.exit(main())
