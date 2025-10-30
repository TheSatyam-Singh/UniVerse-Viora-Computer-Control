from viora_computer_control.llms.google import ChatGoogle
from viora_computer_control.llms.groq import ChatGroq
from viora_computer_control.agent import Agent
from dotenv import load_dotenv
from ui import launch_app
import os

load_dotenv()
google_api_key = os.getenv('GOOGLE_API_KEY')
groq_api_key = os.getenv('GROQ_API_KEY')

# Use ChatGoogle as the main conversational LLM (matches `main.py`) and
# keep ChatGroq available if desired. Adjust model names as needed.
llm = ChatGoogle(model='gemini-2.5-flash-lite', api_key=google_api_key, temperature=0.0)
audio_llm = ChatGroq(model='whisper-large-v3', api_key=groq_api_key, temperature=0.0) if groq_api_key else None

# Speech implementation is not present in this repository. Launch the UI with
# `speech=None` so the GUI still works; recording features will be disabled.
speech = None

# Create the agent using the project's Agent class
agent = Agent(llm=llm, use_vision=True, auto_minimize=False)

launch_app(agent=agent, speech=speech)