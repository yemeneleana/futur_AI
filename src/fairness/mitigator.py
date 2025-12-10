"""
Bias mitigation strategies
"""
from typing import Dict, List
from collections import defaultdict
import statistics


class BiasMitigator:
    """
    Implements various bias mitigation strategies
    """
    
    def __init__(self):
        self.mitigation_history = []
    
    def fairness_aware_reranking(
        self,
        matches: List[Dict],
        patients: List[Dict],
        protected_attribute: str = 'race',
        lambda_fairness: float = 0.3
    ) -> List[Dict]:
        """
        POST-PROCESSING: Re-rank matches to improve fairness
        
        Args:
            matches: List of match results
            patients: Corresponding patient profiles
            protected_attribute: Attribute to balance (e.g., 'race')
            lambda_fairness: Fairness weight (0-1, higher = more fair)
        
        Returns:
            Re-ranked matches
        """
        print(f"\n  Applying fairness-aware re-ranking (λ={lambda_fairness})")
        
        # Calculate current group distribution
        group_counts = defaultdict(int)
        total_eligible = 0
        
        for match, patient in zip(matches, patients):
            if match.get('eligibility_status') == 'eligible':
                group = patient.get(protected_attribute)
                group_counts[group] += 1
                total_eligible += 1
        
        if total_eligible == 0:
            print("    No eligible matches to rerank")
            return matches
        
        # Calculate target proportions (equal representation)
        num_groups = len(group_counts)
        target_proportion = 1.0 / num_groups if num_groups > 0 else 0
        
        # Re-score with fairness adjustment
        adjusted_matches = []
        
        for match, patient in zip(matches, patients):
            original_score = match.get('match_score', 0)
            group = patient.get(protected_attribute)
            
            # Calculate fairness bonus
            current_proportion = group_counts.get(group, 0) / total_eligible if total_eligible > 0 else 0
            
            # Bonus for underrepresented groups
            fairness_bonus = (target_proportion - current_proportion) * 100
            
            # Combined score
            adjusted_score = (
                (1 - lambda_fairness) * original_score + 
                lambda_fairness * fairness_bonus
            )
            
            adjusted_match = match.copy()
            adjusted_match['adjusted_score'] = max(0, min(100, adjusted_score))
            adjusted_match['original_score'] = original_score
            adjusted_match['fairness_bonus'] = fairness_bonus
            adjusted_matches.append(adjusted_match)
        
        # Re-rank by adjusted score
        reranked = sorted(
            adjusted_matches,
            key=lambda x: x['adjusted_score'],
            reverse=True
        )
        
        # Log mitigation
        self.mitigation_history.append({
            'strategy': 'fairness_aware_reranking',
            'lambda': lambda_fairness,
            'protected_attribute': protected_attribute,
            'matches_affected': len(reranked)
        })
        
        print(f"   Re-ranked {len(reranked)} matches")
        
        return reranked
    
    def demographic_aware_threshold(
        self,
        matches: List[Dict],
        patients: List[Dict],
        protected_attribute: str = 'race'
    ) -> List[Dict]:
        """
        IN-PROCESSING: Apply group-specific eligibility thresholds
        
        Args:
            matches: List of match results
            patients: Corresponding patient profiles
            protected_attribute: Attribute to balance
        
        Returns:
            Matches with adjusted eligibility status
        """
        print(f"\n  Applying demographic-aware thresholds")
        
        # Calculate group-specific score distributions
        group_scores = defaultdict(list)
        
        for match, patient in zip(matches, patients):
            group = patient.get(protected_attribute)
            group_scores[group].append(match.get('match_score', 0))
        
        # Calculate group-specific thresholds (use median)
        group_thresholds = {}
        for group, scores in group_scores.items():
            if scores:
                group_thresholds[group] = statistics.median(scores)
        
        print(f"    Group thresholds: {group_thresholds}")
        
        # Apply group-specific thresholds
        adjusted_matches = []
        changes = 0
        
        for match, patient in zip(matches, patients):
            group = patient.get(protected_attribute)
            threshold = group_thresholds.get(group, 70)
            
            adjusted_match = match.copy()
            score = match.get('match_score', 0)
            old_status = match.get('eligibility_status')
            
            # Adjust eligibility based on group threshold
            if score >= threshold:
                new_status = 'eligible'
            elif score >= threshold - 10:
                new_status = 'likely_eligible'
            else:
                new_status = 'ineligible'
            
            adjusted_match['eligibility_status'] = new_status
            adjusted_match['applied_threshold'] = threshold
            adjusted_match['original_eligibility'] = old_status
            
            if old_status != new_status:
                changes += 1
            
            adjusted_matches.append(adjusted_match)
        
        print(f"    Adjusted {changes} eligibility statuses")
        
        # Log mitigation
        self.mitigation_history.append({
            'strategy': 'demographic_aware_threshold',
            'protected_attribute': protected_attribute,
            'changes': changes
        })
        
        return adjusted_matches
    
    def calibration_adjustment(
        self,
        matches: List[Dict],
        patients: List[Dict],
        protected_attribute: str = 'race',
        target_rate: float = 0.5
    ) -> List[Dict]:
        """
        Adjust scores to achieve target eligibility rate per group
        
        Args:
            matches: List of match results
            patients: Corresponding patient profiles
            protected_attribute: Attribute to balance
            target_rate: Target eligibility rate (0-1)
        
        Returns:
            Matches with calibrated scores
        """
        print(f"\n  Applying calibration adjustment (target={target_rate:.1%})")
        
        # Group matches by protected attribute
        group_matches = defaultdict(list)
        for match, patient in zip(matches, patients):
            group = patient.get(protected_attribute)
            group_matches[group].append(match)
        
        calibrated = []
        
        for group, group_match_list in group_matches.items():
            # Calculate current eligibility rate
            eligible_count = sum(1 for m in group_match_list if m['eligibility_status'] == 'eligible')
            current_rate = eligible_count / len(group_match_list) if group_match_list else 0
            
            # Calculate calibration factor
            if current_rate > 0:
                calibration_factor = target_rate / current_rate
            else:
                calibration_factor = 1.0
            
            # Apply calibration
            for match in group_match_list:
                calibrated_match = match.copy()
                original_score = match['match_score']
                calibrated_score = original_score * calibration_factor
                calibrated_score = max(0, min(100, calibrated_score))
                
                calibrated_match['calibrated_score'] = calibrated_score
                calibrated_match['calibration_factor'] = calibration_factor
                
                # Update eligibility status based on calibrated score
                if calibrated_score >= 75:
                    calibrated_match['eligibility_status'] = 'eligible'
                elif calibrated_score >= 60:
                    calibrated_match['eligibility_status'] = 'likely_eligible'
                else:
                    calibrated_match['eligibility_status'] = 'ineligible'
                
                calibrated.append(calibrated_match)
        
        print(f"   Calibrated {len(calibrated)} matches")
        
        return calibrated