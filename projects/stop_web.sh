#!/bin/bash

echo "========================================"
echo "停止服务"
echo "========================================"

# 停止服务
pkill -f 'uvicorn src.api_server:app'

sleep 1

# 检查是否已停止
if lsof -i:8000 > /dev/null 2>&1; then
    echo "❌ 服务仍在运行"
else
    echo "✅ 服务已停止"
fi
