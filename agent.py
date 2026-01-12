import streamlit as st
import google.generativeai as genai

# Configure the Gemini API
if "GOOGLE_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
else:
    st.error("Missing GOOGLE_API_KEY in secrets.toml")

def get_model():
    return genai.GenerativeModel('gemini-flash-latest')

def generate_response(message_history):
    model = get_model()
    # Convert message history to Gemini format if needed, or just use the last prompt with context
    # Gemini 1.5 Flash supports system instructions but for simplicity in this migration 
    # and compatibility with the existing chat structure, we'll format the prompt similarly.
    
    # Construct a chat session
    chat = model.start_chat(history=[])
    
    system_prompt = """You are a helpful assistant named Trizen MedTech whose goal is to aid users with pharmaceutical drug-related questions. 
        Make sure to introduce yourself in your initial message."""
    
    # Simple concatenation for context (or use chat history properly if messages are compatible)
    # For robust chat, we should map roles. 
    # Role mapping: 'user' -> 'user', 'assistant' -> 'model'
    
    history = []
    for m in message_history:
        role = "user" if m["role"] == "user" else "model"
        history.append({"role": role, "parts": [m["content"]]})

    # If history is empty, it's the start
    if not history:
        full_prompt = system_prompt
    else:
        # We can't easily inject system prompt in history list for gemini python sdk safely in all versions 
        # without using system_instruction arg in model creation. 
        # Let's use the model with system instruction if possible, or prepending.
        # Reworking to use generate_content for single turn with context or start_chat
        
        # Proper way with system instruction:
        sys_model = genai.GenerativeModel('gemini-flash-latest', system_instruction=system_prompt)
        chat = sys_model.start_chat(history=history)
        # The last message is usually the trigger in the UI loop, but here message_history is passed.
        # However, the UI calls this for the *initial* message which is empty or just system.
        # Requires careful handling.
        pass

    # Simplified approach for the specific function signature expected by main.py:
    # main.py calls generate_response(st.session_state.messages) for initial hello
    
    if not message_history:
        # Initial greeting
        prompt = system_prompt
        response = model.generate_content(prompt)
        return response.text
    else:
        # This function seems to be used for non-streaming response? 
        # In main.py: 
        # if "messages" not in st.session_state: ... generate_response(...)
        # So it is only used for the first message.
        prompt = system_prompt
        response = model.generate_content(prompt)
        return response.text

def generate_stream(message_history):
    # main.py calls this when user enters a prompt.
    # st.session_state.messages already contains the new user line at the end.
    
    system_prompt = """You are a helpful assistant named Trizen MedTech whose goal is to aid users with pharmaceutical drug-related questions. If a user 
        asks for information about a drug, give a brief description, then list the class of drug, the mechanism of action, and the efficacy presented 
        using quantitative values. Also, list the drug's main competitors in point form, along with a brief description of each. Do not respond to off-topic inquiries"""
    
    model = genai.GenerativeModel('gemini-flash-latest', system_instruction=system_prompt)
    
    # Convert history
    history_for_gemini = []
    # Exclude the very last message which is the current user prompt, as start_chat history shouldn't include it yet 
    # if we want to send it via send_message_stream? 
    # Actually, main.py appends user message to session_state.messages BEFORE calling generate_stream.
    
    user_message = message_history[-1]["content"]
    existing_messages = message_history[:-1]
    
    for m in existing_messages:
        role = "user" if m["role"] == "user" else "model"
        history_for_gemini.append({"role": role, "parts": [m["content"]]})
        
    chat = model.start_chat(history=history_for_gemini)
    
    response = chat.send_message(user_message, stream=True)
    
    # Streamlit write_stream accepts a generator
    for chunk in response:
        yield chunk.text