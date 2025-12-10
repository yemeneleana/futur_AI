"""
Clinical Trial Parser Agent
"""
from typing import Dict
from .base_agent import Agent
from ..llm.ollama_client import OllamaClient as ClaudeClient
from ..llm.prompts import PromptTemplates


class ClinicalTrialParser(Agent):
    """Parses clinical trial eligibility criteria into structured format"""
    
    def __init__(self, llm_client: ClaudeClient):
        super().__init__("TrialParser", "Criteria Parsing")
        self.llm = llm_client
        self.parsed_cache = {}
    
    async def execute(self, input_data: Dict) -> Dict:
        """
        Parse trial eligibility criteria
        
        Args:
            input_data: Dictionary with trial information
        
        Returns:
            Dictionary with structured eligibility criteria
        """
        trial_id = input_data.get('trial_id', 'UNKNOWN')
        
        # Check cache
        if trial_id in self.parsed_cache:
            print(f"  📋 Using cached criteria for {trial_id}")
            return input_data
        
        # If already structured, return as-is
        if 'eligibility_criteria' in input_data and isinstance(input_data['eligibility_criteria'], dict):
            if input_data['eligibility_criteria'].get('inclusion_criteria'):
                self.parsed_cache[trial_id] = input_data
                return input_data
        
        print(f"  🔍 Parsing trial criteria: {trial_id}")
        
        try:
            # Generate prompt
            prompt = PromptTemplates.format_criteria_parsing(
                trial_title=input_data.get('title', ''),
                phase=input_data.get('phase', ''),
                condition=input_data.get('condition', ''),
                criteria_text=input_data.get('criteria_text', '')
            )
            
            # Call LLM
            structured_criteria = self.llm.generate_structured(
                prompt,
                system="You are a clinical trial eligibility criteria parser."
            )
            
            # Update input data with structured criteria
            input_data['eligibility_criteria'] = structured_criteria
            
            # Cache result
            self.parsed_cache[trial_id] = input_data
            
            # Log interaction
            self.log_interaction({
                "action": "criteria_parsing",
                "trial_id": trial_id,
                "status": "success",
                "inclusion_count": len(structured_criteria.get('inclusion_criteria', [])),
                "exclusion_count": len(structured_criteria.get('exclusion_criteria', []))
            })
            
            print(f"    ✅ Parsed {len(structured_criteria.get('inclusion_criteria', []))} inclusion criteria")
            
            return input_data
        
        except Exception as e:
            print(f"    ❌ Error parsing trial {trial_id}: {e}")
            self.log_interaction({
                "action": "criteria_parsing",
                "trial_id": trial_id,
                "status": "error",
                "error": str(e)
            })
            raise