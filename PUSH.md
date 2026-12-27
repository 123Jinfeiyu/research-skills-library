# 推送到 GitHub 与回填飞书链接

## 当前状态：已完成 ✅

GitHub 连接器已授权，`123Jinfeiyu/research-skills-library` 已创建并推送（`main` 分支、3 次提交、27 个文件），真实链接 **https://github.com/123Jinfeiyu/research-skills-library** 已回填飞书文档 `SkoRdJ2Znoqr64xjfXncOcz3nD8` 的卷首高亮块、第一章交付清单、第六章表格与第八章缺口记录。下方保留当时的排查记录与可重跑流程。

---

推送前本仓库已在本地 `git init` 并提交，但**推送需要 GitHub 写权限**。当时的核查结果：

| 检查项 | 结果 |
|---|---|
| 到 github.com 的网络 | 通（`git ls-remote` 可读到远端引用） |
| `gh` CLI | 未安装 |
| `GITHUB_TOKEN` / `GH_TOKEN` | 未设置 |
| SSH 公钥授权 | `ssh -T git@github.com` 返回 `Permission denied (publickey)` |
| Windows 凭据管理器 | 无 github.com 条目 |
| GitHub 连接器 | 未绑定；推荐卡片已展示，等待在卡片上完成授权 |
| 账号线索 | 本机已有仓库 `https://github.com/123Jinfeiyu/spider.git`，公开资料核实账号 `123Jinfeiyu` 存在；目标仓库 `research-skills-library` 目前 404（尚未创建） |

## 方式 A：一行命令（推送 + 回填）

拿到具备 `repo` 权限的 Personal Access Token 后：

```bash
cd 科研skills库
python tools/push_to_github.py --token <TOKEN>
python tools/backfill_feishu_link.py
```

第一条：校验令牌 → 若 `research-skills-library` 不存在则通过 API 创建 → 配置 `origin` → 推送 `main` → 回查 API 核实 → 把真实链接写入 `../资料库/github_repo_url.json`。
第二条：用 `lark-cli docs +update --command str_replace` 逐条把飞书文档 `SkoRdJ2Znoqr64xjfXncOcz3nD8` 里的链接占位、交付清单、第六章阻塞说明、第八章缺口一并改成真实链接与已关闭状态。

令牌只出现在本次进程的 HTTP 头与推送参数里，不写入 `.git/config`、不落盘、不打印。

## 方式 B：连接 GitHub 连接器

在对话里完成 GitHub 连接器授权后说一声「推送科研 skills 库」，由连接器创建仓库并推送，再执行 `python tools/backfill_feishu_link.py` 回填链接。

## 方式 C：手工推送

```bash
cd 科研skills库
git remote add origin https://github.com/<owner>/research-skills-library.git
git branch -M main
git push -u origin main
python tools/backfill_feishu_link.py --url https://github.com/<owner>/research-skills-library
```

## 回填了哪些位置

1. 第一章交付清单：「链接位：待 GitHub 连接器授权后补齐（见第六章）」
2. 第六章表格「GitHub 链接」行：「待授权后补齐（当前未填写，不伪造地址）」
3. 第六章「阻塞原因」「授权后动作」两行
4. 第八章未关闭缺口表「GitHub 仓库链接」行

**未取得授权前不填任何推测地址**——账号可由本机线索推断，但仓库是否存在只能由 API 核实。
