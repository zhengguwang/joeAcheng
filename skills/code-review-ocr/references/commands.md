# OCR Command Reference

## Node 路径
```
C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node.exe
```

## OCR 入口脚本
```
C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules\@alibaba-group\open-code-review\bin\ocr.js
```

## 便捷执行模板
```bash
cd <target-repo-dir> && \
C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node.exe \
"C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules\@alibaba-group\open-code-review\bin\ocr.js" \
<command>
```

## 常用命令

### 委托模式（默认使用）
```bash
# 预览审查范围
ocr delegate preview

# 预览指定分支范围
ocr delegate preview --from main --to feature

# 获取规则
ocr delegate rule file1.go file2.go

# 指定 git 仓库路径
ocr delegate preview --repo /path/to/repo

# 排除特定模式
ocr delegate preview --exclude "*.test.js,*.spec.ts"

# 带业务上下文
ocr delegate preview --background "fix user login timeout"
```

### 全量扫描
```bash
# 扫描整个仓库（无 git 也可用）
ocr scan

# 扫描指定路径
ocr scan --path internal/agent

# 指定仓库根目录
ocr scan --repo /path/to/repo
```

### 规则检查
```bash
# 查看某文件匹配哪些规则
ocr rules check path/to/file.go
```

### 配置管理（默认模式用）
```bash
# 交互式设 provider
ocr config provider

# 交互式选模型
ocr config model

# 直接设值
ocr config set llm.model qwen-max

# 测试连通性
ocr llm test

# 查看内置 provider
ocr llm providers
```

### 会话管理
```bash
ocr session list
ocr viewer    # 启动 WebUI 审查回放
```

## 版本信息
安装于 2026-07-28
