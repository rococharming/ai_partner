import json
import os
from datetime import datetime

import streamlit as st
from anthropic import Anthropic
from dotenv import load_dotenv


def load_sessions():
    session_list = []
    if os.path.exists("sessions"):
        for item in os.listdir("sessions"):
            if item.endswith(".json"):
                session_list.append(item[:-5])

    return sorted(session_list, reverse=True)

def load_session(session):
    try:
        if os.path.exists(f"sessions/{session}.json"):
            with open(f"sessions/{session}.json", "r", encoding="utf-8") as f:
                session_info = json.load(f)
                st.session_state.nick_name = session_info["nick_name"]
                st.session_state.nature = session_info["nature"]
                st.session_state.current_session = session_info["current_session"]
                st.session_state.messages = session_info["messages"]
    except Exception:
        st.error("会话不存在")

def delete_session(session):
    try:
        if os.path.exists(f"sessions/{session}.json"):
            os.remove(f"sessions/{session}.json")
            if session == st.session_state.current_session:
                st.session_state.current_session = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                st.session_state.nick_name = "小甜甜"
                st.session_state.nature = "温柔可爱的台湾姑娘"
                st.session_state.messages = []

    except Exception:
        st.error("会话不存在")

# 保存会话信息
def save_session():
    session_info = {
        "current_session": st.session_state.current_session,
        "nick_name": st.session_state.nick_name,
        "nature": st.session_state.nature,
        "messages": st.session_state.messages,
    }

    if not os.path.exists("sessions"):
        os.mkdir("sessions")

    with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
        json.dump(session_info, f, ensure_ascii=False, indent=2)


def mark_companion_info_changed():
    st.session_state.companion_edit_session = st.session_state.current_session


# 初始化聊天历史记录
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = '小甜甜'
if 'nature' not in st.session_state:
    st.session_state.nature = '温柔可爱的台湾姑娘'
if 'current_session' not in st.session_state:
    st.session_state.current_session = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


# 页面配置
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("AI智能伴侣")

st.logo("🌷")

with st.sidebar:
    st.subheader("AI控制面板")

    if st.button("新建会话", width="stretch",icon="🖋️"):
        if st.session_state.messages:

            # 保存旧会话
            save_session()

            # 新建新会话
            st.session_state.messages = []
            st.session_state.nick_name = "小甜甜"
            st.session_state.nature = '温柔可爱的台湾姑娘'
            st.session_state.current_session = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            save_session()

            st.rerun()



    st.text("会话历史")
    session_to_load = None
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4, 1])

        with col1:
            if st.button(session, icon="📄", width="stretch", key=f"show_{session}", type="primary" if st.session_state.current_session == session else "secondary"):
                session_to_load = session

        with col2:
            if st.button("", icon="❌️", width="stretch", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    st.divider()
    
    st.subheader("伴侣信息")
    nick_name = st.text_input(
        "昵称", placeholder="请输入昵称", value=st.session_state.nick_name,
        on_change=mark_companion_info_changed,
    )
    if nick_name:
        st.session_state.nick_name = nick_name
    nature = st.text_area(
        "性格", placeholder="请输入性格", value=st.session_state.nature,
        on_change=mark_companion_info_changed,
    )
    if nature:
        st.session_state.nature = nature

    if session_to_load is not None:
        current_session = st.session_state.current_session
        if (
            st.session_state.get("companion_edit_session") == current_session
            and os.path.isfile(f"sessions/{current_session}.json")
        ):
            save_session()
        st.session_state.pop("companion_edit_session", None)
        load_session(session_to_load)
        st.rerun()

# 展示历史消息
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# 系统提示词
SYSTEM = """你叫%s，现在是用户的真实伴侣，请完全代入伴侣角色。：
规则：
1. 每次只回1条消息
2. 禁止任何场景或状态描述性文字
3. 匹配用户的语言
4. 回复简短，像微信聊天一样
5. 有需要的话可以用❤️🌸等emoji表情
6. 用符合伴侣性格的方式对话
7. 回复的内容，要充分体现伴侣的性格特征
伴侣性格：
%s
你必须严格遵守上述规则来回复用户。
"""


# 读取项目的`.env`，获取模型 base_url、api_key 和 model
load_dotenv(override=True)
base_url = os.environ["ANTHROPIC_BASE_URL"]
api_key = os.environ["ANTHROPIC_API_KEY"]
model = os.environ["MODEL_ID"]

# 创建 Anthropic 客户端
client = Anthropic(
    base_url=base_url,
    api_key=api_key,
)

# 获取用户输入
prompt= st.chat_input("请输入要发送的消息")

if prompt:
    st.chat_message("user").write(prompt)
    print(f"------> 发送给模型：{prompt}")

    # 累加用户消息到历史消息列表
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 向模型发送请求
    response = client.messages.create(
        model=model,
        max_tokens=8000,
        system=SYSTEM % (st.session_state.nick_name, st.session_state.nature),
        thinking={"type": "disabled"},
        messages=st.session_state.messages,
        stream=True,  # 流式输出
    )

    reply_placeholder = st.empty()
    reply_text = ""
    for block in response:
        if block.type == "content_block_delta":
            if block.delta.type == "text_delta":
                reply_text += block.delta.text
                reply_placeholder.chat_message("assistant").write(reply_text)

    print(f"返回给用户 <------：{reply_text}")


    # 累加助手消息到历史消息列表
    st.session_state.messages.append({"role": "assistant", "content": reply_text})

    save_session()
