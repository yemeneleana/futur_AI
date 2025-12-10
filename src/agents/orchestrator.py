"""
Orchestrator Agent - Coordinates all other agents
"""
from typing import Dict, List
from .base_agent import Agent
from .patient_analyzer import PatientProfileAnalyzer
from .trial_parser import ClinicalTrialParser
from .matching_engine import MatchingEngine
from .explainer import ExplainerAgent
from ..llm.ollama_client import OllamaClient as ClaudeClient


class OrchestratorAgent(Agent):
    """Master agent that coordinates the entire matching workflow"""
    
    def __init__(self, llm_client: ClaudeClient):
        super().__init__("Orchestrator", "Workflow Coordination")
        self.llm = llm_client
        
        # Initialize all specialized agents
        self.patient_analyzer = PatientProfileAnalyzer(llm_client)
        self.trial_parser = ClinicalTrialParser(llm_client)
        self.matching_engine = MatchingEngine(llm_client)
        self.explainer = ExplainerAgent(llm_client)
    
    async def execute(self, input_data: Dict) -> Dict:
        """
        Orchestrate the complete matching workflow
        
        Args:
            input_data: Dictionary with 'patient_data' and 'trials'
        
        Returns:
            Complete matching results with explanations
        """
        print("\n🚀 Starting Orchestrator Workflow")
        print("=" * 60)
        
        # Step 1: Analyze patient profile
        print("\n📋 Step 1: Analyzing Patient Profile")
        patient_profile = await self.patient_analyzer.execute(input_data['patient_data'])
        
        # Step 2: Parse trial criteria
        print("\n📋 Step 2: Parsing Trial Criteria")
        trials = input_data.get('trials', [])
        parsed_trials = []
        
        for i, trial in enumerate(trials, 1):
            print(f"\n  Trial {i}/{len(trials)}")
            parsed_trial = await self.trial_parser.execute(trial)
            parsed_trials.append(parsed_trial)
        
        # Step 3: Generate matches
        print("\n📋 Step 3: Generating Matches")
        matches = []
        
        for i, trial in enumerate(parsed_trials, 1):
            print(f"\n  Match {i}/{len(parsed_trials)}")
            match = await self.matching_engine.execute({
                'patient': patient_profile,
                'trial': trial
            })
            matches.append(match)
        
        # Step 4: Generate explanations
        print("\n📋 Step 4: Generating Explanations")
        explained_matches = []
        
        for i, match in enumerate(matches, 1):
            print(f"\n  Explanation {i}/{len(matches)}")
            explained_match = await self.explainer.execute({
                'match': match,
                'patient': patient_profile,
                'trial': parsed_trials[i-1]
            })
            explained_matches.append(explained_match)
        
        # Step 5: Rank matches by score
        print("\n📋 Step 5: Ranking Matches")
        ranked_matches = sorted(
            explained_matches,
            key=lambda x: x.get('match_score', 0),
            reverse=True
        )
        
        self.log_interaction({
            "action": "workflow_completion",
            "patient_id": patient_profile.get('patient_id'),
            "trials_searched": len(parsed_trials),
            "matches_found": len(ranked_matches)
        })
        
        print("\n" + "=" * 60)
        print(f"✅ Workflow Complete: Found {len(ranked_matches)} matches")
        print("=" * 60 + "\n")
        
        return {
            'patient_profile': patient_profile,
            'matches': ranked_matches,
            'total_trials_searched': len(parsed_trials)
        }