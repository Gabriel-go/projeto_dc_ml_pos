
import streamlit as st
import requests
import uuid
import json

# --- Constants ---
BASE_URL = "http://127.0.0.1:8010"
APP_NAME = "corretorInteligente"
USER_ID = "user123"  # In a real app, this would be dynamic

# --- API Interaction Functions ---

def create_session():
    """Creates a new session with the ADK API."""
    url = f"{BASE_URL}/apps/{APP_NAME}/users/{USER_ID}/sessions"
    try:
        response = requests.post(url)
        response.raise_for_status()
        data = response.json()
        return data['id']
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to create session: {e}")
        return None

def send_message(session_id, text):
    """Sends a message to the ADK agent and returns the events."""
    url = f"{BASE_URL}/run"
    payload = {
        "app_name": APP_NAME,
        "user_id": USER_ID,
        "session_id": session_id,
        "new_message": {
            "role": "user",
            "parts": [{"text": text}]
        }
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to send message: {e}")
        return []

# --- Streamlit App ---

def main():
    st.set_page_config(page_title="Imobiliária Inteligente", page_icon="🏠")

    st.title("🏠 Corretor Inteligente")
    st.caption("Powered by Google ADK Agent")

    # --- Session Management ---
    if "session_id" not in st.session_state:
        with st.spinner("Iniciando sessão com o agente..."):
            session_id = create_session()
            if session_id:
                st.session_state.session_id = session_id
                st.success(f"Connected! Session ID: {session_id}")
            else:
                st.error("Could not connect to the agent server. Is it running on port 8002?")
                st.stop()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # --- Display Chat History ---
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # --- User Input ---
    if prompt := st.chat_input("Como posso ajudar com seus imóveis hoje?"):
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get Agent Response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            with st.spinner("Pensando..."):
                events = send_message(st.session_state.session_id, prompt)
                
                # Parse events to find the model response
                for event in events:
                    if 'content' in event and event['content'] and 'parts' in event['content']:
                        for part in event['content']['parts']:
                            if 'text' in part:
                                full_response += part['text'] + "\n"
            
            if full_response:
                message_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            else:
                 message_placeholder.markdown("*No response text received from agent.*")

if __name__ == "__main__":
    main()
