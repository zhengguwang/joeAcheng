---
name: obsidian
description: "Obsidian 知识库管理与自动化。当用户需要读取/搜索/更新 Obsidian vault 中的笔记，或通过 notesmd-cli 自动化笔记管理工作流时触发。Use for: vault reading, note searching, Markdown management, knowledge base automation."
description_zh: Obsidian 知识库管理与自动化（Windows 适配版）
description_en: Manage and automate Obsidian vaults (Windows-adapted)
version: 1.0.1
homepage: https://github.com/Yakitrak/notesmd-cli
metadata:
  clawdbot:
    emoji: 💎
    requires:
      bins:
      - ~/.workbuddy/bin/notesmd-cli.exe
    install:
    - id: github
      kind: release
      repo: Yakitrak/notesmd-cli
      asset: notesmd-cli_windows_amd64.tar.gz
      bins:
      - notesmd-cli
      label: Install notesmd-cli (Windows binary from GitHub Releases)
trigger_words:
- Obsidian
- 笔记管理
- 知识库
- markdown笔记
- 笔记同步
- 库管理
- obsidian vault
- notesmd
agent_created: false
update_date: '2026-06-30'
data_source: obsidian | 2026-06-30
last_verified: '2026-06-30'
## 请勿使用

- 请勿用于非 Obsidian vault 的文件操作。
- 请勿用于需要实时网络同步的场景（Obsidian 是本地优先）。

## 使用示例

**示例 1：规则查询**
用户："Work有什么规则？"
→ 技能应回答：读取该业务的规则配置和流程说明，按业务逻辑输出。

**示例 2：问题排查**
用户："Work遇到异常怎么办？"
→ 技能应回答：按该业务的异常处理流程逐步排查。

---

# Obsidian (Windows 适配版)

Obsidian vault = a normal folder on disk.

Vault structure (typical)
- Notes: `*.md` (plain text Markdown; edit with any editor)
- Config: `.obsidian/` (workspace + plugin settings; usually don't touch from scripts)
- Canvases: `*.canvas` (JSON)
- Attachments: whatever folder you chose in Obsidian settings (images/PDFs/etc.)

## 前置条件

1. 已安装 [Obsidian](https://obsidian.md/) 桌面应用。
2. 已准备好 vault 目录（建议先在 Obsidian 中创建 vault）。
3. CLI 工具 `notesmd-cli` 已安装（已部署到 `~/.workbuddy/bin/notesmd-cli.exe`）。

## 注册 vault（首次使用）

`notesmd-cli` 需要手动注册 vault 路径：

```bash
~/.workbuddy/bin/notesmd-cli.exe add-vault "C:/Users/209548/your-vault-path"
~/.workbuddy/bin/notesmd-cli.exe set-default-vault your-vault-folder-name
```

查看已注册的 vault：
- `~/.workbuddy/bin/notesmd-cli.exe list-vaults`

## notesmd-cli 快速上手

**搜索**
- 按笔记名搜索：`~/.workbuddy/bin/notesmd-cli.exe search "query"`
- 按内容搜索（返回片段+行号）：`~/.workbuddy/bin/notesmd-cli.exe search-content "query"`

**创建**
- `~/.workbuddy/bin/notesmd-cli.exe create "Folder/New note" --content "..." --open`
- `--open` 需要 Obsidian URI handler（即 Obsidian 已安装）

**查看/列表**
- 列出 vault 内容：`~/.workbuddy/bin/notesmd-cli.exe list`（支持 `--path` 递归显示）
- 打印笔记内容：`~/.workbuddy/bin/notesmd-cli.exe print "path/note"`

**移动/重命名（安全重构）**
- `~/.workbuddy/bin/notesmd-cli.exe move "old/path/note" "new/path/note"`
- 会自动更新 vault 内的 `[[wikilinks]]` 和 Markdown 链接

**删除**
- `~/.workbuddy/bin/notesmd-cli.exe delete "path/note"`

**每日笔记**
- `~/.workbuddy/bin/notesmd-cli.exe daily`（创建或打开当日笔记）

**Frontmatter 操作**
- 查看: `~/.workbuddy/bin/notesmd-cli.exe frontmatter "path/note" --print`
- 设置/编辑: `~/.workbuddy/bin/notesmd-cli.exe frontmatter "path/note" --edit --key <key> --value <value>`
- 删除: `~/.workbuddy/bin/notesmd-cli.exe frontmatter "path/note" --delete --key <key>`

## 路径说明

- Windows 路径使用正斜杠 `/` 或双反斜杠 `\\`
- vault 名通常是 vault 文件夹的名称（而非全路径）
- 注册一次即可，后续所有命令自动使用默认 vault

## 已知问题 / 避坑

- **中文笔记名 + `frontmatter`/`print` 子命令**：对含中文的笔记路径会报 `Cannot find note in vault`（`list`/`search` 能正常识别，但这两个子命令解析中文路径失败）。**绕法**：直接用 Edit 工具改 vault 目录下的 `.md` 文件本体（`E:\Obsidian knowledge\...`），不要依赖 `frontmatter` 子命令改中文笔记。
- **`create` 同名不覆盖**：对已存在的笔记再次 `create` 不会更新内容（静默 exit 0）。需先 `delete` 再 `create`，或直接 Edit 文件。
- **多行中文 content 传参**：在 Git Bash 中用 `$(cat <<'EOF' ... EOF)` 传给 Windows exe 易静默失败（exit 0 但文件未生成）。**最稳**：用 PowerShell 的 here-string `@'...'@` 传给 `create --content`。