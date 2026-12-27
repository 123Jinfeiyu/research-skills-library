# 安装到 WorkBuddy

1. 用户级技能目录：`~/.workbuddy/skills/`（Windows 为 `C:/Users/<用户>/.workbuddy/skills/`）。
2. 把 `skills/<name>` 整个目录复制过去；SKILL.md 的 frontmatter 需含 `name` 与 `description`。
3. 写 `_user_meta.json`（`{"name":"...","installedAt":<毫秒时间戳>,"source":"userImport"}`），并让应用重新扫描技能列表；重启 WorkBuddy 后生效。
4. 用 `skill_management` 或技能设置页核对已启用列表；重名与原本禁用的技能不擅自改动。
5. 安装前按 `research-skill-audit` 做安全审计：提示注入、硬编码凭据、危险命令、外联声明、路径越界。

批量安装示例（Git Bash / PowerShell 同理）：

```bash
for d in skills/*/; do cp -r "$d" ~/.workbuddy/skills/; done
```
