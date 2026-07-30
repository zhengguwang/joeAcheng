#!/bin/bash
# 小红书数据抓取脚本
# 用 agent-browser 打开创作者数据中心，提取笔记数据
# 首次使用需要短信验证码登录，登录后 session 会保持

XHS_OUTPUT="/c/Users/209548/WorkBuddy/2026-07-01-15-38-49/xiaohongshu-output"
TIMESTAMP=$(date +%Y-%m-%d)

echo "📊 小红书数据提取助手"
echo "======================"
echo ""
echo "这个脚本会打开小红书创作者中心的数据页面。"
echo "你可以在页面中查看近期笔记的阅读量、点赞、收藏、评论等数据。"
echo ""
echo "按回车键继续..."
read

# 打开数据中心
echo "🚀 正在打开小红书创作者数据中心..."
agent-browser open "https://creator.xiaohongshu.com/statistics/data-center"
agent-browser wait --load networkidle

echo ""
echo "✅ 页面已打开！"
echo ""
echo "📋 操作指引："
echo "  1. 如果提示登录 → 用手机号+验证码登录"
echo "  2. 查看「笔记分析」或「数据中心」"
echo "  3. 把数据记录到 $XHS_OUTPUT/reviews/$TIMESTAMP-数据来源.md"
echo "     （格式：标题 | 小眼睛 | 点赞 | 收藏 | 评论 | 涨粉）"
echo ""
echo "查看完数据后按回车键关闭浏览器..."
read

agent-browser close
echo "✅ 已关闭浏览器"
echo ""
echo "💡 现在你可以把数据贴给我，我来做复盘分析"
