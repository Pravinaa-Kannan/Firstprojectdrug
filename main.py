import streamlit as st
from agent import generate_stream, generate_response


st.set_page_config(
    page_title="Trizen MedTech | AI-Powered Pharma",
    page_icon="💊",
    layout="wide"
)

# Inject custom CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Sidebar content
with st.sidebar:
    st.title("💊 Trizen MedTech")
    st.markdown("---")
    
    # Founder Profile Section
    st.markdown("### 👨‍💻 Founder Profile")
    st.image("founder_v2.jpg", width=150)
    st.markdown("**Vairagiri prasath .V**")
    st.caption("AI & Data Science Specialist")
    st.markdown("""
    *   **Education:** B.Tech AI & Data Science @ Sona College of Technology
    *   **Focus:** Machine Learning & Cybersecurity
    *   **Skills:** TensorFlow, PyTorch, UI/UX (Figma)
    """)
    
    st.markdown("---")
    st.caption("v2.1 Beta - Powered by Gemini Flash")
    st.markdown("---")
    st.write("📖 **About Trizen MedTech**")
    st.write("Trizen MedTech is a state-of-the-art pharmaceutical research assistant designed to pioneer insights with AI. Founded by Vairagiri Prasath .V.")

# Main content header
st.title("Trizen MedTech")
st.markdown("##### Pioneering pharmaceutical insights with AI.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Use a static greeting to save API quota on startup
    greeting = "Welcome to **Trizen MedTech**. I am your advanced pharmaceutical assistant. How can I assist you with drug data today?"
    st.session_state.messages.append({"role": "assistant", "content": greeting})
    

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    if message["role"] == "assistant":     
        with st.chat_message(name="assistant", avatar="👨‍⚕️"):
            st.markdown(message["content"])
    else:
        with st.chat_message(message["role"]):
            st.write(message["content"])

# Accept user input
if prompt := st.chat_input("Search pharmaceutical database..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

# Display assistant response in chat message container
    with st.chat_message(name="assistant", avatar="👨‍⚕️"):
        stream = generate_stream(st.session_state.messages)
        response = st.write_stream(stream)
    st.session_state.messages.append({"role": "assistant", "content": response})