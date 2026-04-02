#!/bin/bash

echo "========================================"
echo "文章风格分析与改写系统 - 启动脚本"
echo "========================================"
echo ""

# 进入项目目录
cd /workspace/projects

# 检查是否已有服务在运行
if lsof -i:8000 > /dev/null 2>&1; then
    echo "✅ 服务已在运行中"
    echo ""
    echo "访问地址："
    echo "  http://localhost:8000"
    echo ""
    echo "如需重启服务，请运行："
    echo "  pkill -f 'uvicorn src.api_server:app'"
    echo "  bash start_web.sh"
    exit 0
fi

echo "正在启动服务..."
echo ""

# 启动服务
nohup uv run uvicorn src.api_server:app --host 0.0.0.0 --port 8000 > /tmp/api_server.log 2>&1 &

# 等待服务启动
sleep 3

# 检查服务是否启动成功
if lsof -i:8000 > /dev/null 2>&1; then
    echo "✅ 服务启动成功！"
    echo ""
    echo "访问地址："
    echo "  http://localhost:8000"
    echo ""
    echo "测试文档："
    echo "  assets/test_document.docx"
    echo ""
    echo "查看日志："
    echo "  tail -f /tmp/api_server.log"
    echo ""
    echo "停止服务："
    echo "  pkill -f 'uvicorn src.api_server:app'"
else
    echo "❌ 服务启动失败"
    echo ""
    echo "查看错误日志："
    echo "  cat /tmp/api_server.log"
fi
