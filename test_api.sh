#!/bin/bash

echo "========================================"
echo "快速测试脚本"
echo "========================================"
echo ""

# 测试健康检查
echo "1. 测试健康检查..."
curl -s http://localhost:8000/api/health
echo ""
echo ""

# 测试文件上传
echo "2. 测试文件上传..."
RESPONSE=$(curl -s -X POST "http://localhost:8000/api/upload" \
  -F "file=@/workspace/projects/assets/test_document.docx")
echo "$RESPONSE" | python3 -m json.tool
echo ""

echo "✅ 测试完成！"
echo ""
echo "现在你可以在浏览器中访问："
echo "  http://localhost:8000"
