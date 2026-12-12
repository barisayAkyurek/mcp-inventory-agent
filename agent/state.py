from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentState:
    messages: list[dict[str, Any]] = field(default_factory=list)
    tool_history: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    user_request: str = ""
    turn_count: int = 0
    iteration_count: int = 0
    task_status: str = "idle"

    pending_order: dict[str, Any] | None = None

    def start_turn(self, user_message):
        self.user_request = user_message
        self.turn_count += 1
        self.iteration_count = 0
        self.task_status = "running"

        self.messages.append({
            "role": "user",
            "content": user_message
        })