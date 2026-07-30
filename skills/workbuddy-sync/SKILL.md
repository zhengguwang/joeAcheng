---
name: workbuddy-sync
description: 把 ~/.workbuddy 用私有 git 仓库在多台 Windows 电脑间同步（skills/记忆/工作流/配置/聊天记录）。当用户说「同步 workbuddy」「多电脑共用」「跨设备同步 workbuddy 配置」「备份 workbuddy」时调用。
---

# WorkBuddy 多电脑同步

把 `C:\Users\<用户>\.workbuddy` 作为私有 git 仓库，跨 Windows 机器同步 WorkBuddy 的全部可共享数据。

## 触发词
同步 workbuddy / 多电脑共用 / 跨设备同步 / 备份 workbuddy 配置

## 前置条件
- 已 `git init` 且写好 `.gitignore`（白名单见仓库根 `.gitignore`）。
- 已 `git remote add origin <私有仓库HTTPS地址>`。
- **执行含聊天记录的提交前，必须完全关闭 WorkBuddy**（释放 `workbuddy.db` 的 SQLite 锁）。

## 执行流程
1. 确认 WorkBuddy 已关闭（聊天记录同步时必做）。
2. 提交：`git -C %USERPROFILE%\.workbuddy add -A` → `git commit -m "sync: <时间>"`。
3. 推送（PAT 方式，令牌不落盘）：
   - `git -C %USERPROFILE%\.workbuddy remote set-url origin https://<PAT>@github.com/<owner>/<repo>.git`
   - `git -C %USERPROFILE%\.workbuddy push -u origin master`
   - `git -C %USERPROFILE%\.workbuddy remote set-url origin https://github.com/<owner>/<repo>.git`
4. 一键脚本：`%USERPROFILE%\.workbuddy\sync-workbuddy.bat`（关闭态双击）。

## 关键纪律（铁律）
- **同一时间只在一台机器运行 WorkBuddy**，否则 `workbuddy.db` 并发写会损坏。
- 切换机器前：关闭 WB → 提交+推送；换机：先 `git pull` 再启动 WB。

## 安全
- `credentials/`（密钥）默认不入库；跨机带密钥见 `WORKBUDDY_SYNC_GUIDE.md`「密钥安全」一节（git-crypt）。
- PAT 仅临时使用，不写入任何文件。

## 第二台机器
`move %USERPROFILE%\.workbuddy %USERPROFILE%\.workbuddy.bak` → `git clone <HTTPS> %USERPROFILE%\.workbuddy`。

## 参考
- 完整手册：`C:\Users\<用户>\.workbuddy\WORKBUDDY_SYNC_GUIDE.md`
