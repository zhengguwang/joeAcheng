---
name: workbuddy-sync
description: 把 ~/.workbuddy 用私有 git 仓库在多台 Windows 电脑间同步（skills/记忆/工作流/配置/聊天记录）。当用户说「同步 workbuddy」「多电脑共用」「跨设备同步 workbuddy 配置」「备份 workbuddy」时调用。这是一个可手动触发的工作流，按本文件逐步执行即可。
---

# WorkBuddy 多电脑同步（手动触发工作流）

把 `C:\Users\<用户>\.workbuddy` 本身作为私有 git 仓库，跨 Windows 机器同步 WorkBuddy 的全部可共享数据。本 skill 即「工作流」——需要时手动调用，按下面的步骤走完即可。

## 适用场景
- 全 Windows、单用户、双机（或多机）共用 WorkBuddy。
- 同一时间**只在一台机器运行 WorkBuddy**（铁律，见下）。

## 触发词
同步 workbuddy / 多电脑共用 workbuddy / 跨设备同步 workbuddy 配置 / 备份 workbuddy 配置

## 前置条件（已就绪项，首次无需重做）
- 仓库已 `git init`，`.gitignore` 白名单已写好（见仓库根 `.gitignore`）。
- 远程已指向 `https://github.com/zhengguwang/joeAcheng.git`（私有仓库）。
- 已生成 GitHub **Personal Access Token（PAT）**，范围勾 `repo`。
- **执行含聊天记录的提交前，必须完全关闭 WorkBuddy**（释放 `workbuddy.db` 的 SQLite 锁）。

---

## 执行流程

### A. 初始化（仅首次 / 新机）
```bat
REM 1) 进入数据目录并初始化
cd /d %USERPROFILE%\.workbuddy
git init
git config user.email "workbuddy-sync@local"
git config user.name "WorkBuddy Sync"

REM 2) 写入 .gitignore（白名单策略，见仓库根 .gitignore）
REM 3) 关联远程（干净地址，不带令牌）
git remote add origin https://github.com/zhengguwang/joeAcheng.git

REM 4) 首次提交安全内容（skills/记忆/配置，不含 db/credentials）
git add .gitignore skills MEMORY.md memory memery automations mcp.json mcp-approvals.json connectors IDENTITY.md SOUL.md USER.md argv.json expert-history.json settings.json
git commit -m "init workbuddy sync"

REM 5) 推送（见流程 D，PAT 在弹窗输入）
git push -u origin master
```

### B. 日常同步（WorkBuddy 开着也能跑，含安全内容）
适用于同步 skills / 记忆 / 配置 / 工作流——这些不锁文件，WB 运行时也能提交。
```bat
cd /d %USERPROFILE%\.workbuddy
git add -A
git commit -m "sync: %date% %time%"
git push origin master
REM 推送时弹窗：用户名填 GitHub 邮箱，密码处填 PAT（令牌不落盘）
```
> 或双击 `%USERPROFILE%\.workbuddy\sync-workbuddy.bat`，效果相同（但它会一并提交 db，见流程 C）。

### C. 聊天记录同步（必须关 WorkBuddy）
`workbuddy.db` 是 SQLite，WB 运行时被独占锁住，必须**完全关闭 WB** 才能干净提交。
- **最简方式**：完全关闭 WorkBuddy → 双击 `%USERPROFILE%\.workbuddy\sync-workbuddy.bat`（= `add -A` + `commit` + `push`，PAT 在弹窗输入）→ 看到 `Done` 即完成。
- **手动方式**：关 WB 后执行流程 B 的三条命令。

### D. PAT 获取与认证（关键：交互式凭证，令牌不落盘）
**GitHub 已停用账号密码做 git 操作**，HTTPS 推送必须用 PAT 代替密码。
1. GitHub → 右上角头像 → **Settings** → 最底部 **Developer settings** → **Personal access tokens** → **Tokens (classic)**。
2. **Generate new token (classic)** → Note 填 `workbuddy-sync`，Expiration 按需 → 勾选 **`repo`** → **Generate token**。
3. 复制 `ghp_xxx` 令牌（**只显示一次**）。
4. 推送时 git 弹凭证框：用户名填 GitHub 邮箱，**密码处填 PAT**。
   - 令牌经 git 凭据管理器进入 **Windows 凭据管理器**，**不写进任何文件、不进 `.git/config`、不推到 GitHub**。
   - ❌ **不要**把 PAT 写进 `git remote set-url` 的远程地址里（旧写法，已弃用）。

---

## 第二台机器接入
```bat
REM 先备份原机 .workbuddy，避免覆盖
move %USERPROFILE%\.workbuddy %USERPROFILE%\.workbuddy.bak
REM 克隆同步仓库
git clone https://github.com/zhengguwang/joeAcheng.git %USERPROFILE%\.workbuddy
REM 首次启动 WorkBuddy 即读取同步来的 skills/记忆/配置/聊天记录
REM 该机首次推送同样用 PAT 弹窗（无需改 remote）
```

---

## 铁律（切换纪律）
1. **同一时间只在一台机器运行 WorkBuddy** —— 否则 `workbuddy.db`(SQLite) 并发写会损坏。
2. 切换机器前：关闭 WB → 跑 `sync-workbuddy.bat`（提交+推送）。
3. 换到另一台：先 `git pull`，再启动 WB。
4. 第二台如需回写，首次推送加 `-u`：`git push -u origin master`。

---

## 安全
- `credentials/`（密钥）默认不入库（安全默认）。跨机带密钥见 `WORKBUDDY_SYNC_GUIDE.md`「密钥安全」一节（git-crypt）。
- PAT 仅临时在凭证弹窗输入，**不写入任何文件或记忆**。
- ⚠️ 若 PAT / GitHub 密码曾出现在聊天记录里，同步完成后去 GitHub 撤销该 PAT、并改一次 GitHub 密码。

---

## 排错与回滚
- **non-fast-forward（后推被拒）**：说明另一台也写过。保留需要的那台数据，另台先 `git pull --rebase` 或 `git fetch` 后手动取舍，再推。
- **误推**：remote 已锁定为私有仓库 `zhengguwang/joeAcheng`，不会推到别处。
- **回滚**：本地 `.workbuddy.bak` + `git reset --hard <commit>` 可随时还原。
- **令牌泄露**：PAT 不落盘；担心就在 GitHub 撤销该 PAT（repo 范围，无碍其他）。

---

## 参考
- 完整手册：`C:\Users\<用户>\.workbuddy\WORKBUDDY_SYNC_GUIDE.md`
- 一键脚本（关闭态）：`C:\Users\<用户>\.workbuddy\sync-workbuddy.bat`
- 同步白名单：`C:\Users\<用户>\.workbuddy\.gitignore`
