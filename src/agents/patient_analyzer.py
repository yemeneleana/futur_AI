"""
Patient Profile Analyzer Agent
"""
from typing import Dict
from .base_agent import Agent
from ..llm.ollama_client import OllamaClient as ClaudeClient
from ..llm.prompts import PromptTemplates


class PatientProfileAnalyzer(Agent):
    """Analyzes raw patient information and creates structured profiles"""
    
    def __init__(self, llm_client: ClaudeClient):
        super().__init__("PatientAnalyzer", "Profile Analysis")
        self.llm = llm_client
    
    async def execute(self, input_data: Dict) -> Dict:
        """
        Analyze patient information and extract structured data
        
        Args:
            input_data: Dictionary with patient_id and raw_text or structured data
        
        Returns:
            Structured patient profile dictionary
        """
        patient_id = input_data.get('patient_id', 'UNKNOWN')
        
        # If already structured, return as-is
        if 'age' in input_data and 'conditions' in input_data:
            self.log_interaction({
                "action": "profile_analysis",
                "patient_id": patient_id,
                "status": "already_structured"
            })
            return input_data
        
        raw_text = input_data.get('raw_text', '')
        print(f"  🔍 Analyzing patient profile: {patient_id}")
        
        try:
            # Generate prompt
            prompt = PromptTemplates.format_patient_analysis(raw_text)
            
            # Call LLM
            structured_data = self.llm.generate_structured(
                prompt,
                system="You are a medical information extraction expert."
            )
            
            # Add patient ID
            structured_data['patient_id'] = patient_id
            
            # Log interaction
            self.log_interaction({
                "action": "profile_analysis",
                "patient_id": patient_id,
                "status": "success",
                "conditions_found": len(structured_data.get('conditions', []))
            })
            
            print(f"    ✅ Extracted {len(structured_data.get('conditions', []))} conditions")
            
            return structured_data
        
        except Exception as e:
            print(f"    ❌ Error analyzing patient {patient_id}: {e}")
            self.log_interaction({
                "action": "profile_analysis",
                "patient_id": patient_id,
                "status": "error",
                "error": str(e)
            })
            raise