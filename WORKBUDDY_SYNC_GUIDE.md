# WorkBuddy 多电脑共用 · 操作手册

> 方案：把 `~/.workbuddy` 本身作为私有 git 仓库，用 `.gitignore` 只同步可共享内容。
> 适用：全 Windows、单用户双机（非同时运行）。

---

## 一、已同步 vs 不同步

**✅ 同步（白名单，见 `.gitignore`）**
- `skills/`（全部自定义 skill）
- `MEMORY.md` / `memory/` / `memery/`（记忆与偏好）
- `automations/`（工作流）
- `mcp.json` / `mcp-approvals.json` / `connectors/`（连接配置）
- `IDENTITY.md` / `SOUL.md` / `USER.md` / `argv.json` / `expert-history.json` / `settings.json`
- `workbuddy.db`(+wal/shm) / `sessions/`（**聊天记录 + 自动化**，关闭态提交）

**❌ 不同步（安全/体积默认排除）**
- `credentials/`（密钥，安全默认不入库）
- `skills/fault-knowledge-base/data/`（1.9GB 知识库数据，非代码）
- `app/`、`plugins/`、`binaries/`、`skills-marketplace/`、各类日志/缓存（运行时产物）

---

## 二、首次推送（已在主机器完成初始化）

```bat
REM 1) 关联远程（干净地址，不带令牌）
git -C %USERPROFILE%\.workbuddy remote add origin https://github.com/zhengguwang/joeAcheng.git

REM 2) 完全关闭 WorkBuddy，释放 SQLite 锁

REM 3) 全量提交（含聊天记录）
git -C %USERPROFILE%\.workbuddy add -A
git -C %USERPROFILE%\.workbuddy commit -m "full sync"

REM 4) 用 PAT 推送（令牌当密码，推完还原地址）
git -C %USERPROFILE%\.workbuddy remote set-url origin https://<PAT>@github.com/zhengguwang/joeAcheng.git
git -C %USERPROFILE%\.workbuddy push -u origin master
git -C %USERPROFILE%\.workbuddy remote set-url origin https://github.com/zhengguwang/joeAcheng.git
```

**PAT 生成**：GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → 勾 `repo` → Generate。令牌只显示一次，存好。

---

## 三、第二台机器接入

```bat
REM 先备份原机 .workbuddy（避免覆盖）
move %USERPROFILE%\.workbuddy %USERPROFILE%\.workbuddy.bak
REM 克隆同步仓库
git clone https://github.com/zhengguwang/joeAcheng.git %USERPROFILE%\.workbuddy
REM 首次启动 WorkBuddy 即读取同步来的 skills/记忆/配置/聊天记录
```

> 若第二台也要推（回写），首次推送时加 `-u`：
> `git -C %USERPROFILE%\.workbuddy push -u origin master`

---

## 四、日常同步纪律（铁律）

1. **同一时间只在一台机器运行 WorkBuddy** —— 防 `workbuddy.db`(SQLite) 并发写损坏。
2. 切换机器前：关闭 WB → 运行 `sync-workbuddy.bat`（提交 + 推送）。
3. 换到另一台：先 `git pull`，再启动 WB。
4. 已建 `sync-workbuddy.bat` 一键脚本（关闭态下双击 = 提交 + 推送）。

---

## 五、密钥安全（credentials 跨机）

默认 `credentials/` 不入库（安全）。如需真正跨机带密钥：
1. 安装 git-crypt（`scoop install git-crypt` 或编译）。
2. 主机器：`git-crypt init`，再 `git add credentials/ && git commit && git push`。
3. 其他机器：`git clone` 后 `git-crypt unlock <keyfile>`。
> 当前环境无 scoop/choco/winget，git-crypt 未装；临时方案：手动拷贝 `credentials/` 到第二台。

---

## 六、冲突与回滚

- **聊天记录冲突**：SQLite 不支持三方合并。若双机都写过，后推的会被拒（non-fast-forward）。解决：保留需要的那台数据，另台先 `git pull --rebase` 或 `git fetch` 后手动取舍。
- **误推**：URL 已锁定为你的私有仓库 `zhengguwang/joeAcheng`，不会推到别处。
- **回滚**：本地 `.workbuddy.bak` + `git reset --hard <commit>` 可随时还原。
- **令牌泄露**：PAT 仅临时用、不落盘；担心就在 GitHub 撤销该 PAT。

---

## 七、调用 skill

输入「同步 workbuddy」可调 `workbuddy-sync` skill，按本手册执行。
