from viora_computer_control.llms.google import ChatGoogle
from viora_computer_control.agent import Agent, Browser
from dotenv import load_dotenv
import os

load_dotenv()

def main():
    api_key = os.getenv("GOOGLE_API_KEY")
    llm=ChatGoogle(model="gemini-2.5-flash-lite", api_key=api_key, temperature=0.7)
    agent = Agent(llm=llm, browser=Browser.EDGE, use_vision=False, auto_minimize=False)
    print("Viora Computer Control")
    while True:
        ques=input("Enter A Task: ")
        if ques == 'exit':
            break
        else:
            agent.print_response(query=ques)

if __name__ == "__main__":
    main()
