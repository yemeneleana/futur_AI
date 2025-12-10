"""
Data models for patients, trials, and matches
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class PatientProfile:
    """Structured patient information"""
    patient_id: str
    age: int
    gender: str
    race: str
    ethnicity: str
    conditions: List[str] = field(default_factory=list)
    medications: List[str] = field(default_factory=list)
    lab_values: Dict[str, float] = field(default_factory=dict)
    zip_code: str = ""
    insurance_status: str = "unknown"
    language: str = "English"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "patient_id": self.patient_id,
            "age": self.age,
            "gender": self.gender,
            "race": self.race,
            "ethnicity": self.ethnicity,
            "conditions": self.conditions,
            "medications": self.medications,
            "lab_values": self.lab_values,
            "zip_code": self.zip_code,
            "insurance_status": self.insurance_status,
            "language": self.language
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create from dictionary"""
        return cls(**data)


@dataclass
class ClinicalTrial:
    """Clinical trial information"""
    trial_id: str
    title: str
    phase: str
    condition: str
    eligibility_criteria: Dict = field(default_factory=dict)
    location: str = ""
    sponsor: str = ""
    status: str = "Recruiting"
    
    def to_dict(self) -> Dict:
        return {
            "trial_id": self.trial_id,
            "title": self.title,
            "phase": self.phase,
            "condition": self.condition,
            "eligibility_criteria": self.eligibility_criteria,
            "location": self.location,
            "sponsor": self.sponsor,
            "status": self.status
        }


@dataclass
class TrialMatch:
    """Match result between patient and trial"""
    patient_id: str
    trial_id: str
    match_score: float
    eligibility_status: str  # "eligible", "likely_eligible", "ineligible"
    explanation: str = ""
    eligibility_checks: List[str] = field(default_factory=list)
    demographic_flags: Dict[str, bool] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict:
        return {
            "patient_id": self.patient_id,
            "trial_id": self.trial_id,
            "match_score": self.match_score,
            "eligibility_status": self.eligibility_status,
            "explanation": self.explanation,
            "eligibility_checks": self.eligibility_checks,
            "demographic_flags": self.demographic_flags,
            "timestamp": self.timestamp
        }