from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig
from prompt import user_goal_prompt
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Optional, Callable, Dict, Any
import asyncio
import google.generativeai as genai

def test_api_key(google_api_key: str) -> bool:
    """Test if the API key is valid by making a simple request."""
    try:
        genai.configure(api_key=google_api_key.strip())
        # Try to list models to test the API key
        models = genai.list_models()
        return True
    except Exception:
        return False

def initialize_model(google_api_key: str) -> ChatGoogleGenerativeAI:
    """Initialize the Google Generative AI model with proper configuration."""
    try:
        # Validate API key format
        if not google_api_key or len(google_api_key.strip()) < 10:
            raise Exception("Invalid API key format. Please provide a valid Google AI Studio API key.")
        
        # Configure the Google Generative AI
        genai.configure(api_key=google_api_key.strip())
        
        return ChatGoogleGenerativeAI(
            google_api_key=google_api_key.strip(),
            model="gemini-1.5-flash",  # Updated to current model name
            temperature=0.7,
            convert_system_message_to_human=True
        )
    except Exception as e:
        raise Exception(f"Failed to initialize Google AI model: {str(e)}")

async def generate_learning_path(
    model: ChatGoogleGenerativeAI,
    user_goal: str
) -> str:
    """Generate a learning path based on the user's goal."""
    try:
        messages = [HumanMessage(content=f"{user_goal_prompt}\nUser Goal: {user_goal}")]
        response = await model.ainvoke(messages)
        return response.content
    except Exception as e:
        raise Exception(f"Failed to generate learning path: {str(e)}")

def run_agent_sync(
    google_api_key: str,
    user_goal: str,
    progress_callback: Optional[Callable[[str], None]] = None
) -> Dict[str, Any]:
    """Run the learning path generation synchronously."""
    async def runner():
        try:
            if progress_callback:
                progress_callback("Initializing model... ✅")
            
            model = initialize_model(google_api_key)
            
            if progress_callback:
                progress_callback("Generating learning path... ✅")
            
            content = await generate_learning_path(model, user_goal)
            return {"response": content}
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}")
            raise e

    return asyncio.run(runner())
