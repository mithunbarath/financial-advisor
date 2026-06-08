"""
Conversation Memory Module
==========================
Manages conversation history and transient execution context 
to support multi-turn query continuity.
"""

from datetime import datetime
from typing import List, Dict, Any


class ConversationMemory:
    """
    Session memory manager storing conversational logs and contextual variables.
    """

    def __init__(self):
        self.conversation_history: List[Dict[str, Any]] = []
        self.financial_context: Dict[str, Any] = {}
        self.session_start = datetime.now()
        self.turn_count = 0

    def add_turn(self, role: str, content: str):
        """Adds a turn to conversation log."""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "turn": self.turn_count
        })
        self.turn_count += 1

    def update_financial_context(self, key: str, value: Any):
        """Saves a parameter or cached analysis in the session context."""
        self.financial_context[key] = value

    def get_financial_context(self, key: str = None) -> Any:
        """Retrieves active parameters or analysis cache from session context."""
        if key:
            return self.financial_context.get(key)
        return self.financial_context

    def clear_context(self):
        """Clears cached queries and focus parameters."""
        self.financial_context.clear()

    def get_recent_history(self, turns: int = 3) -> List[Dict[str, Any]]:
        """Returns the last N logs for LLM prompt context packaging."""
        # Multiplied by 2 to capture both User and Assistant turns
        return self.conversation_history[-(turns * 2):] if self.conversation_history else []

    def get_summary(self) -> str:
        """Generates a brief summary of the conversation history."""
        if not self.conversation_history:
            return "No previous interactions in this session."
            
        user_queries = [
            turn["content"] for turn in self.conversation_history 
            if turn["role"] == "user"
        ]
        
        # Format the last 3 user questions
        last_queries = [f"'{q}'" for q in user_queries[-3:]]
        summary = f"{len(user_queries)} turns | Topics: {', '.join(last_queries)}"
        
        # Include current month focus if active
        month_focus = self.get_financial_context("current_month_focus")
        if month_focus:
            summary += f" | Focus Month: {month_focus}"
            
        return summary
