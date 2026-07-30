#!/bin/bash
# 小红书浏览器自动上传脚本
# 使用 agent-browser 自动打开创作者平台并引导发布
# 首次使用需要手动扫码/短信登录，登录后会话保持

XHS_OUTPUT="/c/Users/209548/WorkBuddy/2026-07-01-15-38-49/xiaohongshu-output"
COOKIE_FILE="$XHS_OUTPUT/.browser_cookies"

echo "📱 小红书发布助手"
echo "=================="
echo ""

# 检查是否有今天生成的草稿
TODAY=$(date +%F)
DRAFT_DIR="$XHS_OUTPUT/drafts/$TODAY"

if [ ! -d "$DRAFT_DIR" ]; then
  echo "⚠️  今天还没有生成草稿，请先生成内容"
  exit 1
fi

echo "📄 找到草稿: $DRAFT_DIR"
ls -la "$DRAFT_DIR"
echo ""

echo "🚀 启动浏览器..."
echo "将打开小红书创作者平台，请完成以下操作："
echo "  1. 如果提示登录 → 用手机号+验证码登录或扫码"
echo "  2. 登录成功后 → 进入发布页面"
echo "  3. 选择图文上传 → 上传配图"
echo "  4. 复制文案粘贴 → 发布"
echo ""
echo "按回车键继续..."
read

agent-browser open https://creator.xiaohongshu.com/publish/publish
agent-browser wait --load networkidle

echo ""
echo "✅ 浏览器已打开！"
echo "📋 提示："
echo "  文案文件: $DRAFT_DIR/post.md"
echo "  配图文件: $DRAFT_DIR/image-*.jpg"
echo ""
echo "发布完成后按回车键关闭浏览器..."
read

agent-browser close
echo "✅ 已关闭浏览器"

# 询问是否标记为已发布
echo ""
echo "这篇笔记发布成功了吗？(y/n)"
read PUBLISHED
if [ "$PUBLISHED" == "y" ]; then
  mkdir -p "$XHS_OUTPUT/published/$TODAY"
  mv "$DRAFT_DIR"/* "$XHS_OUTPUT/published/$TODAY/"
  rmdir "$DRAFT_DIR" 2>/dev/null
  echo "✅ 已移入 published/$TODAY"
fi

echo "🎉 完成！"
