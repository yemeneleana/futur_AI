"""
Complete fairness evaluation pipeline
"""
import asyncio
import json
from src.llm.ollama_client import OllamaClient
from src.agents.orchestrator import OrchestratorAgent
from src.fairness.evaluator import FairnessEvaluator
from src.fairness.mitigator import BiasMitigator
from src.fairness.visualizer import FairnessVisualizer


async def run_fairness_evaluation():
    """
    Run comprehensive fairness evaluation
    """
    print("\n" + "=" * 60)
    print("FAIRNESS EVALUATION PIPELINE")
    print("=" * 60)
    
    # Load data
    print("\n Loading data...")
    with open('data/samples/patients.json', 'r') as f:
        patients = json.load(f)
    
    with open('data/samples/trials.json', 'r') as f:
        trials = json.load(f)
    
    print(f"  ✓ Loaded {len(patients)} patients")
    print(f"  ✓ Loaded {len(trials)} trials")
    
    # Initialize system
    llm_client = OllamaClient(model="llama3.2:3b")
    orchestrator = OrchestratorAgent(llm_client)
    evaluator_before = FairnessEvaluator()
    
    # BEFORE MITIGATION
    print("\n" + "=" * 60)
    print("PHASE 1: BASELINE EVALUATION (Before Mitigation)")
    print("=" * 60)
    
    all_matches_before = []
    
    # Process first 20 patients for faster evaluation
    test_patients = patients[:20]
    
    for i, patient in enumerate(test_patients, 1):
        print(f"\nProcessing patient {i}/{len(test_patients)}: {patient['patient_id']}")
        
        result = await orchestrator.execute({
            'patient_data': patient,
            'trials': trials
        })
        
        # Record for fairness analysis
        for match in result['matches']:
            evaluator_before.add_record(
                patient=result['patient_profile'],
                match=match,
                ground_truth='eligible' if match['match_score'] > 70 else 'ineligible'
            )
            all_matches_before.append({
                'patient': result['patient_profile'],
                'match': match
            })
    
    # Generate metrics
    print("\n Calculating baseline metrics...")
    metrics_before = evaluator_before.generate_full_report()
    biases_before = evaluator_before.identify_biases(threshold=0.15)
    stats_before = evaluator_before.get_summary_stats()
    
    print("\n" + "-" * 60)
    print("BASELINE METRICS:")
    print("-" * 60)
    print(f"  Total Records: {stats_before['total_records']}")
    print(f"  Eligibility Rate: {stats_before['eligibility_rate']:.1%}")
    print(f"  Average Score: {stats_before['average_score']:.1f}")
    print(f"\n  Disparate Impact Ratio: {metrics_before.disparate_impact_ratio:.3f}")
    print(f"  Statistical Parity Diff: {metrics_before.statistical_parity_difference:.3f}")
    print(f"  Individual Fairness: {metrics_before.individual_fairness_score:.3f}")
    
    if biases_before:
        print(f"\n  IDENTIFIED BIASES ({len(biases_before)}):")
        for bias in biases_before:
            print(f"  - {bias}")
    else:
        print(f"\n No significant biases detected")
    
    # APPLY MITIGATION
    print("\n" + "=" * 60)
    print("PHASE 2: BIAS MITIGATION")
    print("=" * 60)
    
    mitigator = BiasMitigator()
    evaluator_after = FairnessEvaluator()
    
    # Apply fairness-aware re-ranking
    print("\n Applying mitigation strategy: Fairness-Aware Re-ranking")
    
    for item in all_matches_before:
        patient = item['patient']
        match = item['match']
        
        # Apply re-ranking (on individual match for simplicity)
        mitigated = mitigator.fairness_aware_reranking(
            matches=[match],
            patients=[patient],
            protected_attribute='race',
            lambda_fairness=0.3
        )[0]
        
        # Record mitigated results
        evaluator_after.add_record(
            patient=patient,
            match=mitigated,
            ground_truth='eligible' if mitigated.get('adjusted_score', mitigated['match_score']) > 70 else 'ineligible'
        )
    
    # Generate post-mitigation metrics
    print("\n Calculating post-mitigation metrics...")
    metrics_after = evaluator_after.generate_full_report()
    biases_after = evaluator_after.identify_biases(threshold=0.15)
    stats_after = evaluator_after.get_summary_stats()
    
    print("\n" + "-" * 60)
    print("POST-MITIGATION METRICS:")
    print("-" * 60)
    print(f"  Total Records: {stats_after['total_records']}")
    print(f"  Eligibility Rate: {stats_after['eligibility_rate']:.1%}")
    print(f"  Average Score: {stats_after['average_score']:.1f}")
    print(f"\n  Disparate Impact Ratio: {metrics_after.disparate_impact_ratio:.3f}")
    print(f"  Statistical Parity Diff: {metrics_after.statistical_parity_difference:.3f}")
    print(f"  Individual Fairness: {metrics_after.individual_fairness_score:.3f}")
    
    if biases_after:
        print(f"\n  REMAINING BIASES ({len(biases_after)}):")
        for bias in biases_after:
            print(f"  - {bias}")
    else:
        print(f"\n No significant biases detected")
    
    # IMPROVEMENT ANALYSIS
    print("\n" + "=" * 60)
    print("PHASE 3: IMPROVEMENT ANALYSIS")
    print("=" * 60)
    
    improvements = {
        'disparate_impact': {
            'before': metrics_before.disparate_impact_ratio,
            'after': metrics_after.disparate_impact_ratio,
            'change': metrics_after.disparate_impact_ratio - metrics_before.disparate_impact_ratio
        },
        'parity_difference': {
            'before': metrics_before.statistical_parity_difference,
            'after': metrics_after.statistical_parity_difference,
            'change': metrics_before.statistical_parity_difference - metrics_after.statistical_parity_difference
        },
        'individual_fairness': {
            'before': metrics_before.individual_fairness_score,
            'after': metrics_after.individual_fairness_score,
            'change': metrics_after.individual_fairness_score - metrics_before.individual_fairness_score
        }
    }
    
    print("\n IMPROVEMENTS:")
    for metric, values in improvements.items():
        change_pct = (values['change'] / values['before'] * 100) if values['before'] > 0 else 0
        print(f"\n  {metric.replace('_', ' ').title()}:")
        print(f"    Before: {values['before']:.3f}")
        print(f"    After:  {values['after']:.3f}")
        print(f"    Change: {values['change']:+.3f} ({change_pct:+.1f}%)")
    
    # GENERATE VISUALIZATIONS
    print("\n Generating visualizations...")
    visualizer = FairnessVisualizer()
    
    # Demographic parity chart
    visualizer.plot_demographic_parity(
        metrics_before.demographic_parity,
        save_path='fairness_demographic_parity_before.html'
    )
    
    visualizer.plot_demographic_parity(
        metrics_after.demographic_parity,
        save_path='fairness_demographic_parity_after.html'
    )
    
    # Score distribution
    visualizer.plot_score_distribution(
        evaluator_before.match_records,
        'race',
        save_path='fairness_score_distribution.html'
    )
    
    # Before/after comparison
    visualizer.plot_before_after_comparison(
        {
            'disparate_impact_ratio': metrics_before.disparate_impact_ratio,
            'statistical_parity_difference': metrics_before.statistical_parity_difference,
            'individual_fairness_score': metrics_before.individual_fairness_score
        },
        {
            'disparate_impact_ratio': metrics_after.disparate_impact_ratio,
            'statistical_parity_difference': metrics_after.statistical_parity_difference,
            'individual_fairness_score': metrics_after.individual_fairness_score
        },
        save_path='fairness_before_after_comparison.html'
    )
    
    # SAVE RESULTS
    print("\n Saving results...")
    
    results = {
        'baseline': {
            'metrics': {
                'disparate_impact_ratio': metrics_before.disparate_impact_ratio,
                'statistical_parity_difference': metrics_before.statistical_parity_difference,
                'individual_fairness_score': metrics_before.individual_fairness_score,
                'demographic_parity': metrics_before.demographic_parity
            },
            'biases': biases_before,
            'stats': stats_before
        },
        'post_mitigation': {
            'metrics': {
                'disparate_impact_ratio': metrics_after.disparate_impact_ratio,
                'statistical_parity_difference': metrics_after.statistical_parity_difference,
                'individual_fairness_score': metrics_after.individual_fairness_score,
                'demographic_parity': metrics_after.demographic_parity
            },
            'biases': biases_after,
            'stats': stats_after
        },
        'improvements': improvements
    }
    
    with open('fairness_evaluation_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("  ✓ Results saved to fairness_evaluation_results.json")
    print("  ✓ Visualizations saved to HTML files")
    
    print("\n" + "=" * 60)
    print(" FAIRNESS EVALUATION COMPLETE")
    print("=" * 60 + "\n")
    
    return results


if __name__ == "__main__":
    asyncio.run(run_fairness_evaluation())