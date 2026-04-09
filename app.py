import streamlit as st
import requests
import json
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="DeepSeek Chatbot | OpenRouter",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .stTextInput > div > div > input {
        border-radius: 20px;
    }
    .stButton > button {
        border-radius: 20px;
        background-color: #0f172a;
        color: white;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        background-color: #1e293b;
        transform: translateY(-2px);
    }
    .chat-message {
        padding: 1rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
        display: flex;
        gap: 1rem;
    }
    .user-message {
        background-color: #2563eb;
        color: white;
    }
    .assistant-message {
        background-color: #eef2ff;
        color: #0f172a;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I'm DeepSeek assistant powered by OpenRouter. How can I help you today? 🤖"}
    ]

if "api_key_configured" not in st.session_state:
    st.session_state.api_key_configured = False

# Sidebar configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    
    # OpenRouter API Key input
    api_key = st.text_input(
        "OpenRouter API Key",
        type="password",
        placeholder="sk-or-v1-...",
        help="Get your API key from https://openrouter.ai/keys"
    )
    
    if api_key:
        st.session_state.api_key = api_key
        st.session_state.api_key_configured = True
        st.success("✅ API Key configured!")
    else:
        st.warning("⚠️ Please enter your OpenRouter API key")
    
    st.divider()
    
    # Model selection
    model = st.selectbox(
        "Select Model",
        ["deepseek/deepseek-chat", "deepseek/deepseek-coder"],
        help="DeepSeek models available via OpenRouter"
    )
    
    st.divider()
    
    # Temperature slider
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1,
        help="Higher = more creative, Lower = more focused"
    )
    
    st.divider()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Chat cleared! How can I help you? 🤖"}
        ]
        st.rerun()
    
    st.divider()
    
    # GitHub info
    st.markdown("""
    ### 📦 Repository
    **MOBAPPS2K6**
    
    ### 📄 License
    MIT
    
    ### 🔗 Links
    - [OpenRouter Docs](https://openrouter.ai/docs)
    - [DeepSeek Model](https://openrouter.ai/deepseek/deepseek-chat)
    """)

# Main chat interface
st.title("🤖 DeepSeek Chatbot")
st.caption("Powered by OpenRouter API | Angular-style UI Framework")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            st.caption(f"Model: {model}")

# Chat input
if prompt := st.chat_input("Ask DeepSeek anything..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Check if API key is configured
    if not st.session_state.get("api_key_configured", False):
        with st.chat_message("assistant"):
            st.error("⚠️ Please configure your OpenRouter API key in the sidebar first!")
        st.session_state.messages.append({
            "role": "assistant",
            "content": "⚠️ Please configure your OpenRouter API key in the sidebar first!"
        })
    else:
        # Call OpenRouter API
        with st.chat_message("assistant"):
            with st.spinner("DeepSeek is thinking..."):
                try:
                    # Prepare API request
                    headers = {
                        "Authorization": f"Bearer {st.session_state.api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://mobapps2k6.streamlit.app",
                        "X-Title": "DeepSeek Chatbot Streamlit"
                    }
                    
                    # Prepare messages (exclude system messages if any)
                    api_messages = [
                        {"role": msg["role"], "content": msg["content"]}
                        for msg in st.session_state.messages
                    ]
                    
                    payload = {
                        "model": model,
                        "messages": api_messages,
                        "temperature": temperature,
                        "max_tokens": 1024
                    }
                    
                    # Make API call
                    response = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        assistant_response = result["choices"][0]["message"]["content"]
                        
                        # Display response
                        st.markdown(assistant_response)
                        st.caption(f"Model: {model} | Temperature: {temperature}")
                        
                        # Add to history
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": assistant_response
                        })
                    else:
                        error_msg = f"API Error: {response.status_code} - {response.text}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": f"❌ {error_msg}"
                        })
                        
                except requests.exceptions.Timeout:
                    st.error("Timeout error: API request took too long")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.8rem;'>
        <p>🚀 Deployed with Streamlit | 🔐 Secure API Key Management | 🤖 DeepSeek Model via OpenRouter</p>
        <p>📦 GitHub: MOBAPPS2K6 | 📄 MIT License</p>
    </div>
    """,
    unsafe_allow_html=True
)
