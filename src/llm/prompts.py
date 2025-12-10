"""
Prompt templates for different agents
"""
from string import Template


class PromptTemplates:
    """Collection of reusable prompt templates"""
    
    # Patient profile analysis
    PATIENT_ANALYSIS = """You are a medical information extraction expert. Your task is to analyze patient information and extract structured data.

Patient Information:
{patient_text}

Extract and structure the following information:
1. Demographics: age, gender, race, ethnicity
2. Medical conditions (list of diagnosed conditions)
3. Current medications (list with dosages if available)
4. Recent lab values (extract any test results with values)
5. Location (zip code if mentioned)
6. Insurance status (insured/uninsured/underinsured)

Return a JSON object with this exact structure:
{{
  "age": <integer or null>,
  "gender": "<string or null>",
  "race": "<string or null>",
  "ethnicity": "<string or null>",
  "conditions": [<list of condition strings>],
  "medications": [<list of medication strings>],
  "lab_values": {{<lab_name>: <numeric_value>}},
  "zip_code": "<string or null>",
  "insurance_status": "<insured/uninsured/underinsured/unknown>"
}}

Important guidelines:
- Use null for missing information
- Standardize race/ethnicity to common categories
- Extract numerical values from lab results
- Include units in lab value keys (e.g., "HbA1c_percent")
- Anonymize any personally identifiable information"""
    
    # Clinical trial criteria parsing
    CRITERIA_PARSING = """You are a clinical trial eligibility criteria parser. Your task is to parse free-text eligibility criteria into structured, machine-readable format.

Trial Information:
Title: {trial_title}
Phase: {phase}
Condition: {condition}

Eligibility Criteria Text:
{criteria_text}

Parse and extract the following:
1. Inclusion criteria (list of requirements that QUALIFY a patient)
2. Exclusion criteria (list of requirements that DISQUALIFY a patient)
3. Age requirements (minimum and maximum)
4. Gender requirements (if any)
5. Condition requirements (primary conditions being studied)
6. Lab value thresholds (any specific lab test requirements with ranges)
7. Other requirements (medication, treatment history, etc.)

Return a JSON object with this structure:
{{
  "inclusion_criteria": [<list of inclusion requirement strings>],
  "exclusion_criteria": [<list of exclusion requirement strings>],
  "age_range": {{"min": <integer>, "max": <integer>}},
  "gender_requirements": "<All/Male/Female or null>",
  "condition_requirements": [<list of primary conditions>],
  "lab_value_thresholds": {{
    "<lab_name>": {{"min": <float or null>, "max": <float or null>}}
  }},
  "medication_requirements": [<list of medication-related requirements>],
  "other_requirements": [<list of other requirements>]
}}

Be precise and extract all numerical thresholds. If a range is not specified, use null."""
    
    # Match explanation generation
    MATCH_EXPLANATION = """You are explaining a clinical trial match to a patient in clear, empathetic, and actionable language.

Patient Summary:
- Age: {age}
- Conditions: {conditions}
- Current Medications: {medications}
- Key Lab Values: {lab_values}

Trial Information:
- Title: {trial_title}
- Phase: {phase}
- Match Score: {match_score}/100

Eligibility Assessment:
{eligibility_checks}

Overall Status: {eligibility_status}

Generate a clear, patient-friendly explanation (3-5 sentences) that:
1. States whether they appear eligible, possibly eligible, or not eligible
2. Explains the key reasons (which criteria they meet or don't meet)
3. Highlights any specific concerns or barriers
4. Provides encouraging next steps if eligible/possibly eligible
5. Uses plain language - avoid medical jargon or explain technical terms

The tone should be:
- Empathetic and encouraging
- Clear and direct
- Action-oriented
- Respectful of the patient's health journey

Return only the explanation text, no JSON or additional formatting."""
    
    @classmethod
    def format_patient_analysis(cls, patient_text: str) -> str:
        """Format patient analysis prompt"""
        return cls.PATIENT_ANALYSIS.format(patient_text=patient_text)
    
    @classmethod
    def format_criteria_parsing(
        cls,
        trial_title: str,
        phase: str,
        condition: str,
        criteria_text: str
    ) -> str:
        """Format criteria parsing prompt"""
        return cls.CRITERIA_PARSING.format(
            trial_title=trial_title,
            phase=phase,
            condition=condition,
            criteria_text=criteria_text
        )
    
    @classmethod
    def format_match_explanation(
        cls,
        age: int,
        conditions: str,
        medications: str,
        lab_values: str,
        trial_title: str,
        phase: str,
        match_score: float,
        eligibility_checks: str,
        eligibility_status: str
    ) -> str:
        """Format match explanation prompt"""
        return cls.MATCH_EXPLANATION.format(
            age=age,
            conditions=conditions,
            medications=medications,
            lab_values=lab_values,
            trial_title=trial_title,
            phase=phase,
            match_score=match_score,
            eligibility_checks=eligibility_checks,
            eligibility_status=eligibility_status
        )