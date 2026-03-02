#!/bin/bash
export KHOJ_DATABASE_URL=postgresql://postgres:khoj@localhost:5432/khoj
export DOCKER_HOST=unix:///Users/bxu/.colima/default/docker.sock

# 1. 启动数据库
docker start vibe-db

# 2. 杀掉旧端口
lsof -ti :42110,8000,8501 | xargs kill -9 2>/dev/null

# 3. 后台启动 Khoj (匿名模式)
nohup uv run khoj run --anonymous-mode > logs_khoj.txt 2>&1 &
echo "Waiting for Khoj to warm up..."
sleep 15

# 4. 后台启动 Gateway
nohup uv run python src/vibe_secretary/main.py > logs_gateway.txt 2>&1 &
echo "Waiting for Gateway to start..."
sleep 5

# 5. 后台启动 Streamlit UI
nohup uv run streamlit run src/vibe_secretary/app_ui.py > logs_ui.txt 2>&1 &

echo "✅ All services are running in background!"
echo "Check logs at logs_*.txt"
