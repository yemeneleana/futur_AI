"""
Sample clinical trials data
"""

SAMPLE_TRIALS = [
    {
        "trial_id": "NCT04567890",
        "title": "Phase 3 Study of Novel GLP-1 Agonist for Type 2 Diabetes",
        "phase": "Phase 3",
        "condition": "Type 2 Diabetes",
        "criteria_text": """
        Inclusion Criteria:
        - Age 18-75 years
        - Diagnosed with Type 2 Diabetes for at least 1 year
        - HbA1c between 7.0% and 10.0%
        - Currently on stable dose of Metformin for at least 3 months
        - BMI between 25-40 kg/m²
        
        Exclusion Criteria:
        - Type 1 Diabetes or secondary diabetes
        - Pregnancy or breastfeeding
        - Severe kidney disease (eGFR < 30 ml/min)
        - Recent cardiovascular event (within 6 months)
        - History of pancreatitis
        - Uncontrolled hypertension (BP > 160/100 mmHg)
        """,
        "location": "Multiple sites across United States",
        "sponsor": "Example Pharmaceuticals Inc.",
        "status": "Recruiting"
    },
    {
        "trial_id": "NCT04789123",
        "title": "Combination Therapy for Hypertension and Diabetes",
        "phase": "Phase 2",
        "condition": "Hypertension",
        "criteria_text": """
        Inclusion Criteria:
        - Age 21-70 years
        - Diagnosed hypertension (BP > 140/90 mmHg)
        - May have co-existing Type 2 Diabetes
        - Currently on 1-2 antihypertensive medications
        
        Exclusion Criteria:
        - Secondary hypertension
        - Recent stroke or heart attack (within 1 year)
        - Severe kidney or liver disease
        - Pregnant or planning pregnancy
        """,
        "location": "California, Texas, New York",
        "sponsor": "CardioHealth Research Foundation",
        "status": "Recruiting"
    },
    {
        "trial_id": "NCT05123456",
        "title": "Lifestyle Intervention for Pre-Diabetes",
        "phase": "Phase 4",
        "condition": "Pre-Diabetes",
        "criteria_text": """
        Inclusion Criteria:
        - Age 30-65 years
        - HbA1c between 5.7% and 6.4% (pre-diabetes range)
        - BMI > 25 kg/m²
        - No current diabetes medications
        - Willing to participate in lifestyle modification program
        
        Exclusion Criteria:
        - Diagnosed Type 1 or Type 2 Diabetes
        - Recent weight loss surgery
        - Serious medical conditions limiting exercise
        - Current participation in other weight loss programs
        """,
        "location": "Nationwide (50 sites)",
        "sponsor": "National Institute of Diabetes",
        "status": "Recruiting"
    }
]


def get_sample_trials():
    """Return sample trials"""
    return SAMPLE_TRIALS


def save_sample_trials():
    """Save sample trials to JSON"""
    import json
    
    with open("data/samples/trials.json", 'w') as f:
        json.dump(SAMPLE_TRIALS, f, indent=2)
    
    print(f"✅ Saved {len(SAMPLE_TRIALS)} trials to data/samples/trials.json")


if __name__ == "__main__":
    save_sample_trials()