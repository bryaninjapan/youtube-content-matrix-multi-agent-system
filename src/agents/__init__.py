"""
Agent Registry - 智能體註冊中心
Centralized registry for all analysis agents in the system.
"""

from typing import Dict, Type
from .base_agent import BaseAgent


class AgentRegistry:
    """
    註冊及管理所有智能體的中心樞紐
    Central hub for registering and managing all agents in the system.
    """

    _agents: Dict[str, Type[BaseAgent]] = {}

    @classmethod
    def register(cls, name: str, agent_class: Type[BaseAgent]) -> None:
        """
        將新智能體註冊到系統
        Register a new agent class to the system.

        Args:
            name: Agent identifier (e.g., 'trend_scout', 'visual_critic')
            agent_class: The agent class to register
        """
        cls._agents[name] = agent_class

    @classmethod
    def get(cls, name: str) -> Type[BaseAgent]:
        """
        取得已註冊的智能體
        Get a registered agent class by name.
        """
        if name not in cls._agents:
            raise ValueError(f"Agent '{name}' not registered. Available: {list(cls._agents.keys())}")
        return cls._agents[name]

    @classmethod
    def list_agents(cls) -> Dict[str, Type[BaseAgent]]:
        """
        列出所有已註冊的智能體
        List all registered agents.
        """
        return cls._agents.copy()

    @classmethod
    def clear(cls) -> None:
        """
        清空所有已註冊的智能體（主要用於測試）
        Clear all registered agents (primarily for testing).
        """
        cls._agents.clear()


__all__ = ["BaseAgent", "AgentRegistry"]
