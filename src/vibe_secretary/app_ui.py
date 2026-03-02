import streamlit as st
import httpx
import json

# 配置页面
st.set_page_config(page_title="Vibe Secretary - 小秘", page_icon="🤖")

st.title("🤖 Vibe Secretary - 小秘")
st.caption("基于 Khoj 的本地 RAG 秘书 | 安全隔离层已启动")

# 初始化聊天历史
if "messages" not in st.session_state:
    st.session_state.messages = []

# 显示历史消息
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 处理用户输入
if prompt := st.chat_input("你想咨询什么？"):
    # 1. 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. 调用我们的 Gateway API
    with st.chat_message("assistant"):
        with st.spinner("正在检索知识库..."):
            try:
                response = httpx.post(
                    "http://localhost:8000/chat",
                    json={"prompt": prompt},
                    timeout=60.0
                )
                if response.status_code == 200:
                    data = response.json()
                    
                    # 处理不同的返回格式 (Khoj vs Firewall)
                    if "answer" in data:
                        # 这是我们防火墙拦截的消息
                        answer = data["answer"]
                    elif "response" in data:
                        # 这是 Khoj 正常的返回
                        answer = data["response"]
                    else:
                        # 其他情况
                        answer = str(data)
                        
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                    # 如果有安全标记，显示警告
                    if data.get("flagged"):
                        st.warning("⚠️ 该请求已被安全过滤器拦截，未转发至 AI 引擎。")
                else:
                    st.error(f"API 错误: {response.status_code}")
            except Exception as e:
                st.error(f"无法连接到网关: {e}")
