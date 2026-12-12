
import asyncio
import sys
from pathlib import Path


# Projenin ana dizini

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


# Agent bileşenleri

from agent.agent import run_agent
from agent.state import AgentState


def create_agent_state():
    """
    Yeni bir Agent oturumu oluşturur.
    """

    return AgentState()


def get_agent_response(message, state):
    """
    Kullanıcı mesajını Agent'a gönderir
    ve oluşturulan cevabı döndürür.
    """

    return asyncio.run(
        run_agent(message, state)
    )
