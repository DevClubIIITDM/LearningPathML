
import streamlit as st
from utils import run_agent_sync, test_api_key

st.set_page_config(page_title="Learning Path Generator", page_icon="🤖", layout="wide")

st.title("Day-wise Learning Path Generator")

# Initialize session state for progress
if 'current_step' not in st.session_state:
    st.session_state.current_step = ""
if 'is_generating' not in st.session_state:
    st.session_state.is_generating = False

# Sidebar for API configuration
st.sidebar.header("Configuration")
google_api_key = st.sidebar.text_input("Google AI Studio API Key", type="password", 
                                      help="Get your API key from https://aistudio.google.com/app/apikey")

# Quick guide before goal input
st.info("""
**Quick Guide:**
1. Get your Google AI Studio API key from: https://aistudio.google.com/app/apikey
2. Enter the API key in the sidebar
3. Enter a clear learning goal, for example:
    - "I want to learn python basics in 3 days"
    - "I want to learn data science basics in 10 days"
""")

# Main content area
st.header("Enter Your Goal")
user_goal = st.text_input("Enter your learning goal:",
                        help="Describe what you want to learn, and we'll generate a structured path.")

def update_progress(msg):
    st.session_state.current_step = msg
    st.info(msg)

if st.button("Generate Learning Path"):
    if not google_api_key:
        st.error("Please enter your Google AI Studio API key in the sidebar.")
    elif not user_goal:
        st.warning("Please enter your learning goal.")
    else:
        # Test API key first
        with st.spinner("Validating API key..."):
            if not test_api_key(google_api_key):
                st.error("❌ Invalid API key. Please check your Google AI Studio API key and try again.")
                st.info("Make sure you're using a valid API key from: https://aistudio.google.com/app/apikey")
                st.stop()
        
        st.session_state.is_generating = True
        try:
            result = run_agent_sync(
                google_api_key=google_api_key,
                user_goal=user_goal,
                progress_callback=update_progress
            )
            st.header("Your Learning Path")
            if result and "response" in result:
                st.markdown(result["response"])
            else:
                st.error("No results were generated. Please try again.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.error("Please check your API key and try again.")
        finally:
            st.session_state.is_generating = False
