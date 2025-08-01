"""
Streamlit Web App for Quran Multi-Agent AI System
Simple and clean interface for employer demonstration
"""

import streamlit as st
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from core.supervisor import QuranAppSupervisor

def initialize_session_state():
    """Initialize session state variables."""
    if 'supervisor' not in st.session_state:
        st.session_state.supervisor = QuranAppSupervisor()
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []

def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Quran AI Assistant",
        page_icon="🕌",
        layout="centered"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # App header
    st.title("Quran AI Assistant")
    st.markdown("Ask anything about Islam - powered by Multi-Agent AI")
    
    # Chat interface
    chat_container = st.container()
    
    # Display chat history
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
    
    # User input
    if prompt := st.chat_input("Ask me anything Islamic..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.write(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.supervisor.process_request(prompt)
                    st.write(response)
                    
                    # Add assistant response to chat history
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                except Exception as e:
                    error_msg = f"I apologize, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Sidebar with information
    with st.sidebar:
        st.markdown("### System Features")
        st.markdown("""
        - **Islamic Scholar**: General Islamic Q&A
        - **Prayer Assistant**: Prayer times & tracking
        - **Verse Finder**: Quranic verse search
        - **Dua Helper**: Situational supplications
        """)
        
        st.markdown("### Sample Questions")
        st.markdown("""
        - "What are the Five Pillars of Islam?"
        - "Show me Ayat al-Kursi"
        - "What dua should I say before traveling?"
        - "When is the next prayer time?"
        """)
        
        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

if __name__ == "__main__":
    main()
