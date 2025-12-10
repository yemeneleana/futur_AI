"""
Explainer Agent
"""
from typing import Dict
from .base_agent import Agent
from ..llm.ollama_client import OllamaClient as ClaudeClient
from ..llm.prompts import PromptTemplates


class ExplainerAgent(Agent):
    """Generates human-readable explanations for match results"""
    
    def __init__(self, llm_client: ClaudeClient):
        super().__init__("Explainer", "Explanation Generation")
        self.llm = llm_client
    
    async def execute(self, input_data: Dict) -> Dict:
        """
        Generate explanation for a match result
        
        Args:
            input_data: Dictionary with 'match', 'patient', and 'trial'
        
        Returns:
            Enhanced match dictionary with explanation
        """
        match = input_data['match']
        patient = input_data['patient']
        trial = input_data['trial']
        
        print(f"  💬 Generating explanation for {match['patient_id']} → {match['trial_id']}")
        
        try:
            # Format patient and trial info
            conditions_str = ', '.join(patient.get('conditions', []))
            medications_str = ', '.join(patient.get('medications', [])) or 'None'
            lab_values_str = ', '.join([f"{k}: {v}" for k, v in patient.get('lab_values', {}).items()])
            eligibility_checks_str = '\n'.join(match.get('eligibility_checks', []))
            
            # Generate prompt
            prompt = PromptTemplates.format_match_explanation(
                age=patient.get('age', 'Unknown'),
                conditions=conditions_str or 'None',
                medications=medications_str,
                lab_values=lab_values_str or 'None',
                trial_title=trial.get('title', 'Unknown'),
                phase=trial.get('phase', 'Unknown'),
                match_score=match.get('match_score', 0),
                eligibility_checks=eligibility_checks_str,
                eligibility_status=match.get('eligibility_status', 'unknown')
            )
            
            # Generate explanation
            explanation = self.llm.generate(
                prompt,
                system="You are a compassionate healthcare communicator.",
                temperature=0.7
            )
            
            match['explanation'] = explanation.strip()
            
            self.log_interaction({
                "action": "explanation_generation",
                "match_id": f"{match['patient_id']}_{match['trial_id']}",
                "status": "success"
            })
            
            print(f"    ✅ Explanation generated")
            
            return match
        
        except Exception as e:
            print(f"    ❌ Error generating explanation: {e}")
            match['explanation'] = self._generate_fallback_explanation(match)
            
            self.log_interaction({
                "action": "explanation_generation",
                "match_id": f"{match['patient_id']}_{match['trial_id']}",
                "status": "fallback"
            })
            
            return match
    
    def _generate_fallback_explanation(self, match: Dict) -> str:
        """Generate simple fallback explanation"""
        score = match.get('match_score', 0)
        status = match.get('eligibility_status', 'unknown')
        
        if status == 'eligible':
            return f"You appear eligible for this trial (match: {score:.0f}%). Contact the study coordinator to confirm and discuss next steps."
        elif status == 'likely_eligible':
            return f"You may be eligible (match: {score:.0f}%). Some criteria need verification. Contact the coordinator for assessment."
        else:
            return f"Based on initial screening, you may not meet all criteria (match: {score:.0f}%). Discuss with the coordinator as circumstances vary."