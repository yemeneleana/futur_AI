"""
Test the multi-agent system
"""
import asyncio
import json
from src.llm.ollama_client import OllamaClient
from src.agents.orchestrator import OrchestratorAgent


async def test_single_match():
    """Test matching a single patient to trials"""
    
    print("\n" + "=" * 60)
    print("TESTING MULTI-AGENT SYSTEM")
    print("=" * 60)
    
    # Initialize
    llm_client = OllamaClient(model="llama3.2:3b")
    orchestrator = OrchestratorAgent(llm_client)
    
    # Load sample data
    with open('data/samples/patients.json', 'r') as f:
        patients = json.load(f)
    
    with open('data/samples/trials.json', 'r') as f:
        trials = json.load(f)
    
    # Test with first patient
    test_patient = patients[0]
    
    print(f"\nTest Patient: {test_patient['patient_id']}")
    print(f"  Age: {test_patient['age']}")
    print(f"  Race: {test_patient['race']}")
    print(f"  Conditions: {', '.join(test_patient['conditions'])}")
    
    # Run matching
    result = await orchestrator.execute({
        'patient_data': test_patient,
        'trials': trials
    })
    
    # Display results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    
    print(f"\nPatient: {result['patient_profile']['patient_id']}")
    print(f"Matches Found: {len(result['matches'])}")
    
    for i, match in enumerate(result['matches'], 1):
        print(f"\n--- Match #{i} ---")
        print(f"Trial: {match['trial_id']}")
        print(f"Score: {match['match_score']}%")
        print(f"Status: {match['eligibility_status']}")
        print(f"\nExplanation:")
        print(match['explanation'])
    
    # Save results
    with open('test_results.json', 'w') as f:
        json.dump(result, f, indent=2, default=str)
    
    print("\n✅ Results saved to test_results.json")


if __name__ == "__main__":
    asyncio.run(test_single_match())