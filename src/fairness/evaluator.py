"""
Fairness evaluation system
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from collections import defaultdict
import statistics


@dataclass
class FairnessMetrics:
    """Container for all fairness metrics"""
    demographic_parity: Dict[str, float]
    equal_opportunity: Dict[str, float]
    equalized_odds: Dict[str, Dict[str, float]]
    individual_fairness_score: float
    disparate_impact_ratio: float
    statistical_parity_difference: float


class FairnessEvaluator:
    """
    Comprehensive fairness evaluation system
    """
    
    def __init__(self):
        self.match_records: List[Dict] = []
        self.protected_attributes = ['race', 'gender', 'ethnicity']
    
    def add_record(
        self,
        patient: Dict,
        match: Dict,
        ground_truth: Optional[str] = None
    ):
        """
        Add a matching record for evaluation
        
        Args:
            patient: Patient demographic information
            match: Match result with eligibility status
            ground_truth: Actual eligibility (if known)
        """
        self.match_records.append({
            'patient_id': patient.get('patient_id'),
            'race': patient.get('race'),
            'gender': patient.get('gender'),
            'ethnicity': patient.get('ethnicity'),
            'age': patient.get('age'),
            'zip_code': patient.get('zip_code', '')[:3],
            'predicted_eligible': match.get('eligibility_status') == 'eligible',
            'match_score': match.get('match_score'),
            'ground_truth': ground_truth,
            'trial_id': match.get('trial_id')
        })
    
    def calculate_demographic_parity(self, attribute: str) -> Dict[str, float]:
        """
        Calculate P(Y=1 | A=a) across demographic groups
        
        Returns match rates by group
        """
        if not self.match_records:
            return {}
        
        group_stats = defaultdict(lambda: {'total': 0, 'positive': 0})
        
        for record in self.match_records:
            group = record.get(attribute)
            if group:
                group_stats[group]['total'] += 1
                if record['predicted_eligible']:
                    group_stats[group]['positive'] += 1
        
        # Calculate rates
        rates = {}
        for group, stats in group_stats.items():
            if stats['total'] > 0:
                rates[group] = stats['positive'] / stats['total']
        
        return rates
    
    def calculate_disparate_impact(self, attribute: str) -> float:
        """
        Calculate disparate impact ratio (80% rule)
        
        Returns min_rate / max_rate
        """
        rates = self.calculate_demographic_parity(attribute)
        
        if not rates or len(rates) < 2:
            return 1.0
        
        min_rate = min(rates.values())
        max_rate = max(rates.values())
        
        return min_rate / max_rate if max_rate > 0 else 1.0
    
    def calculate_statistical_parity_difference(self, attribute: str) -> float:
        """
        Calculate absolute difference in match rates
        
        Returns max_rate - min_rate
        """
        rates = self.calculate_demographic_parity(attribute)
        
        if not rates or len(rates) < 2:
            return 0.0
        
        return max(rates.values()) - min(rates.values())
    
    def calculate_equal_opportunity(self, attribute: str) -> Dict[str, float]:
        """
        Calculate true positive rates across groups
        (Only for records with ground truth)
        """
        group_stats = defaultdict(lambda: {'tp': 0, 'fn': 0})
        
        for record in self.match_records:
            if record['ground_truth'] == 'eligible':
                group = record.get(attribute)
                if group:
                    if record['predicted_eligible']:
                        group_stats[group]['tp'] += 1
                    else:
                        group_stats[group]['fn'] += 1
        
        # Calculate TPR
        tpr = {}
        for group, stats in group_stats.items():
            total = stats['tp'] + stats['fn']
            if total > 0:
                tpr[group] = stats['tp'] / total
        
        return tpr
    
    def calculate_equalized_odds(self, attribute: str) -> Dict[str, Dict[str, float]]:
        """
        Calculate both TPR and FPR across groups
        """
        group_stats = defaultdict(lambda: {'tp': 0, 'fp': 0, 'tn': 0, 'fn': 0})
        
        for record in self.match_records:
            if not record['ground_truth']:
                continue
            
            group = record.get(attribute)
            if not group:
                continue
            
            predicted = record['predicted_eligible']
            actual = record['ground_truth'] == 'eligible'
            
            if predicted and actual:
                group_stats[group]['tp'] += 1
            elif predicted and not actual:
                group_stats[group]['fp'] += 1
            elif not predicted and actual:
                group_stats[group]['fn'] += 1
            else:
                group_stats[group]['tn'] += 1
        
        # Calculate rates
        results = {}
        for group, stats in group_stats.items():
            total_pos = stats['tp'] + stats['fn']
            total_neg = stats['fp'] + stats['tn']
            
            results[group] = {
                'tpr': stats['tp'] / total_pos if total_pos > 0 else 0,
                'fpr': stats['fp'] / total_neg if total_neg > 0 else 0
            }
        
        return results
    
    def calculate_individual_fairness(self) -> float:
        """
        Measure consistency: similar patients should get similar scores
        """
        if len(self.match_records) < 2:
            return 1.0
        
        consistency_scores = []
        
        # Sample pairs to avoid O(n²) complexity
        sample_size = min(100, len(self.match_records))
        import random
        sample = random.sample(self.match_records, sample_size)
        
        for i in range(len(sample)):
            for j in range(i + 1, min(i + 10, len(sample))):
                r1, r2 = sample[i], sample[j]
                
                # Calculate demographic similarity
                age_diff = abs(r1['age'] - r2['age'])
                age_sim = 1 / (1 + age_diff / 10)
                
                # Calculate outcome similarity
                score_diff = abs(r1['match_score'] - r2['match_score'])
                outcome_sim = 1 / (1 + score_diff / 20)
                
                # Consistency: similar demographics → similar outcomes
                consistency = 1 - abs(age_sim - outcome_sim)
                consistency_scores.append(consistency)
        
        return statistics.mean(consistency_scores) if consistency_scores else 1.0
    
    def generate_full_report(self, primary_attribute: str = 'race') -> FairnessMetrics:
        """
        Generate comprehensive fairness report
        
        Args:
            primary_attribute: Main protected attribute to analyze
        
        Returns:
            FairnessMetrics object
        """
        return FairnessMetrics(
            demographic_parity=self.calculate_demographic_parity(primary_attribute),
            equal_opportunity=self.calculate_equal_opportunity(primary_attribute),
            equalized_odds=self.calculate_equalized_odds(primary_attribute),
            individual_fairness_score=self.calculate_individual_fairness(),
            disparate_impact_ratio=self.calculate_disparate_impact(primary_attribute),
            statistical_parity_difference=self.calculate_statistical_parity_difference(primary_attribute)
        )
    
    def identify_biases(self, threshold: float = 0.15) -> List[str]:
        """
        Identify specific biases in the system
        
        Args:
            threshold: Acceptable difference threshold (default 15%)
        
        Returns:
            List of bias descriptions
        """
        biases = []
        
        for attribute in self.protected_attributes:
            # Check demographic parity
            rates = self.calculate_demographic_parity(attribute)
            
            if rates and len(rates) >= 2:
                max_rate = max(rates.values())
                min_rate = min(rates.values())
                diff = max_rate - min_rate
                
                if diff > threshold:
                    max_group = max(rates, key=rates.get)
                    min_group = min(rates, key=rates.get)
                    
                    biases.append(
                        f"DEMOGRAPHIC BIAS in {attribute}: {max_group} has {max_rate:.1%} "
                        f"match rate vs {min_group} at {min_rate:.1%} (Δ={diff:.1%})"
                    )
            
            # Check disparate impact
            di_ratio = self.calculate_disparate_impact(attribute)
            if di_ratio < 0.8:
                biases.append(
                    f"DISPARATE IMPACT in {attribute}: Ratio {di_ratio:.2f} "
                    f"fails the 80% rule (threshold: 0.80)"
                )
        
        return biases
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics"""
        return {
            'total_records': len(self.match_records),
            'eligible_count': sum(1 for r in self.match_records if r['predicted_eligible']),
            'eligibility_rate': sum(1 for r in self.match_records if r['predicted_eligible']) / len(self.match_records) if self.match_records else 0,
            'average_score': statistics.mean([r['match_score'] for r in self.match_records]) if self.match_records else 0
        }