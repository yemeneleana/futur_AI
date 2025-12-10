"""
Base agent class for all specialized agents
"""
from abc import ABC, abstractmethod
from typing import Dict, List
import json


class Agent(ABC):
    """
    Abstract base class for all agents in the system
    """
    
    def __init__(self, name: str, role: str):
        """
        Initialize agent
        
        Args:
            name: Agent name (e.g., "PatientAnalyzer")
            role: Agent role description (e.g., "Profile Analysis")
        """
        self.name = name
        self.role = role
        self.memory: List[Dict] = []
        self.max_memory = 10  # Keep last 10 interactions
    
    @abstractmethod
    async def execute(self, input_data: Dict) -> Dict:
        """
        Execute agent's primary task
        
        Args:
            input_data: Input dictionary specific to agent
        
        Returns:
            Output dictionary with results
        """
        pass
    
    def log_interaction(self, interaction: Dict):
        """
        Log agent interaction for context and debugging
        
        Args:
            interaction: Dictionary containing interaction details
        """
        self.memory.append(interaction)
        
        # Keep only recent interactions
        if len(self.memory) > self.max_memory:
            self.memory = self.memory[-self.max_memory:]
    
    def get_context(self, last_n: int = 5) -> str:
        """
        Get recent context as formatted string
        
        Args:
            last_n: Number of recent interactions to include
        
        Returns:
            Formatted context string
        """
        recent = self.memory[-last_n:] if self.memory else []
        return json.dumps(recent, indent=2)
    
    def get_stats(self) -> Dict:
        """Get agent statistics"""
        return {
            "name": self.name,
            "role": self.role,
            "total_interactions": len(self.memory)
        }
    
    def __repr__(self) -> str:
        return f"Agent(name={self.name}, role={self.role})"