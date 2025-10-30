from PyQt6.QtCore import Qt, QThread, pyqtSignal
import sys
import os
sys.path.append(os.path.dirname(__file__))
from viora_computer_control.agent import Agent

class SpeechThread(QThread):
    finished = pyqtSignal(str)
    def __init__(self, speech=None):
        super().__init__()
        self.speech = speech

    def run(self):
        # If there's no speech implementation, emit empty string
        if not self.speech:
            self.finished.emit("")
            return
        response = self.speech.process_audio()
        # Expect response to have .content; fall back to str(response)
        try:
            content = response.content
        except Exception:
            content = str(response)
        self.finished.emit(content)

class AgentThread(QThread):
    finished = pyqtSignal(str)
    def __init__(self, agent:Agent=None, query: str = ''):
        super().__init__()
        self.agent = agent
        self.query = query

    def run(self):
        response = self.agent.invoke(self.query)
        # Agent.invoke returns an AgentResult-like object; emit content or error
        try:
            content = response.content if getattr(response, 'content', None) else response.error
        except Exception:
            content = str(response)
        self.finished.emit(content or "")