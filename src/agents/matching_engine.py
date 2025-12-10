"""
Matching Engine Agent
"""
from typing import Dict, List
from .base_agent import Agent


class MatchingEngine(Agent):
    """Scores patient-trial matches based on eligibility criteria"""
    
    def __init__(self, llm_client=None):
        super().__init__("MatchingEngine", "Match Scoring")
        self.llm = llm_client
    
    async def execute(self, input_data: Dict) -> Dict:
        """
        Calculate match score between patient and trial
        
        Args:
            input_data: Dictionary with 'patient' and 'trial'
        
        Returns:
            Match result dictionary with score and eligibility status
        """
        patient = input_data['patient']
        trial = input_data['trial']
        criteria = trial.get('eligibility_criteria', {})
        
        patient_id = patient.get('patient_id', 'UNKNOWN')
        trial_id = trial.get('trial_id', 'UNKNOWN')
        
        print(f"  🎯 Matching {patient_id} to {trial_id}")
        
        # Initialize score and checks
        score = 0
        eligibility_checks = []
        
        # 1. AGE CHECK (20 points)
        age_range = criteria.get('age_range', {})
        patient_age = patient.get('age', 0)
        
        if age_range:
            min_age = age_range.get('min', 0)
            max_age = age_range.get('max', 150)
            
            if min_age <= patient_age <= max_age:
                score += 20
                eligibility_checks.append(f"✓ Age requirement met ({patient_age} is within {min_age}-{max_age})")
            else:
                eligibility_checks.append(f"✗ Age requirement not met ({patient_age} is outside {min_age}-{max_age})")
        else:
            score += 20
            eligibility_checks.append("✓ No age restriction")
        
        # 2. CONDITION MATCH (40 points)
        patient_conditions = set([c.lower() for c in patient.get('conditions', [])])
        required_conditions = set([c.lower() for c in criteria.get('condition_requirements', [])])
        
        if required_conditions:
            matching_conditions = patient_conditions.intersection(required_conditions)
            if matching_conditions:
                score += 40
                eligibility_checks.append(f"✓ Condition match: {', '.join(matching_conditions)}")
            else:
                eligibility_checks.append(f"✗ Required condition not found")
        else:
            score += 40
            eligibility_checks.append("✓ No specific condition requirement")
        
        # 3. LAB VALUES CHECK (30 points)
        lab_thresholds = criteria.get('lab_value_thresholds', {})
        patient_labs = patient.get('lab_values', {})
        
        if lab_thresholds:
            lab_points = 30 / len(lab_thresholds)
            
            for lab_name, thresholds in lab_thresholds.items():
                patient_lab_value = None
                for patient_lab_key, value in patient_labs.items():
                    if lab_name.lower() in patient_lab_key.lower():
                        patient_lab_value = value
                        break
                
                if patient_lab_value is not None:
                    min_val = thresholds.get('min')
                    max_val = thresholds.get('max')
                    
                    in_range = True
                    if min_val is not None and patient_lab_value < min_val:
                        in_range = False
                    if max_val is not None and patient_lab_value > max_val:
                        in_range = False
                    
                    if in_range:
                        score += lab_points
                        eligibility_checks.append(f"✓ {lab_name}: {patient_lab_value} (within range)")
                    else:
                        eligibility_checks.append(f"✗ {lab_name}: {patient_lab_value} (outside range)")
        else:
            score += 30
            eligibility_checks.append("✓ No specific lab requirements")
        
        # 4. GENDER CHECK (10 points)
        gender_req = criteria.get('gender_requirements')
        patient_gender = patient.get('gender', '').lower()
        
        if gender_req and gender_req.lower() != 'all':
            if gender_req.lower() == patient_gender:
                score += 10
                eligibility_checks.append(f"✓ Gender requirement met")
            else:
                eligibility_checks.append(f"✗ Gender requirement not met")
        else:
            score += 10
            eligibility_checks.append("✓ No gender restriction")
        
        # Normalize score
        score = max(0, min(100, score))
        
        # Determine eligibility status
        if score >= 75:
            eligibility_status = "eligible"
        elif score >= 60:
            eligibility_status = "likely_eligible"
        else:
            eligibility_status = "ineligible"
        
        # Create match result
        match_result = {
            'patient_id': patient_id,
            'trial_id': trial_id,
            'match_score': round(score, 1),
            'eligibility_status': eligibility_status,
            'eligibility_checks': eligibility_checks,
            'demographic_flags': {
                'minority_group': patient.get('race', '').lower() not in ['white', 'caucasian'],
                'underserved_zipcode': patient.get('zip_code', '').startswith('90'),
                'uninsured': patient.get('insurance_status', '').lower() in ['uninsured', 'underinsured']
            }
        }
        
        self.log_interaction({
            "action": "match_scoring",
            "patient_id": patient_id,
            "trial_id": trial_id,
            "score": score,
            "status": eligibility_status
        })
        
        print(f"    ✅ Match score: {score:.1f}% ({eligibility_status})")
        
        return match_result