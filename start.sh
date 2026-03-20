#!/bin/bash
# 人脸识别签到系统 - 一键启动脚本

echo "=========================================="
echo "  人脸识别签到系统 - Docker 启动"
echo "=========================================="

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "[ERROR] 未找到 Docker，请先安装 Docker Desktop"
    exit 1
fi

if ! docker info &> /dev/null; then
    echo "[ERROR] Docker 未运行，请启动 Docker Desktop"
    exit 1
fi

echo "[INFO] 构建并启动所有服务..."
echo "[INFO] 首次启动需要编译 dlib (约10-20分钟)，请耐心等待..."
echo ""

# 构建并启动
docker compose up --build -d

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "  启动成功！"
    echo "  前端界面: http://localhost"
    echo "  后端API:  http://localhost:8000"
    echo "  API文档:  http://localhost:8000/docs"
    echo "  默认管理员: admin / admin123"
    echo "=========================================="
else
    echo "[ERROR] 启动失败，查看日志: docker compose logs"
fi
