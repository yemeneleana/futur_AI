"""
Generate synthetic patient data for testing
"""
import random
from typing import List, Dict
from src.data.models import PatientProfile


class SyntheticPatientGenerator:
    """Generate diverse synthetic patient profiles"""
    
    RACES = [
        "White",
        "Black or African American",
        "Asian",
        "Hispanic or Latino",
        "Native American",
        "Pacific Islander"
    ]
    
    GENDERS = ["Male", "Female"]
    
    CONDITIONS = [
        "Type 2 Diabetes",
        "Hypertension",
        "Heart Disease",
        "Asthma",
        "Depression",
        "Arthritis",
        "High Cholesterol",
        "Chronic Kidney Disease"
    ]
    
    MEDICATIONS = [
        "Metformin", "Lisinopril", "Atorvastatin", 
        "Amlodipine", "Omeprazole", "Levothyroxine"
    ]
    
    def generate_patient(self, patient_id: str) -> PatientProfile:
        """Generate a single synthetic patient"""
        age = random.randint(18, 80)
        gender = random.choice(self.GENDERS)
        race = random.choice(self.RACES)
        
        # Select 1-3 conditions
        num_conditions = random.randint(1, 3)
        conditions = random.sample(self.CONDITIONS, num_conditions)
        
        # Select medications (0-4)
        num_meds = random.randint(0, 4)
        medications = random.sample(self.MEDICATIONS, num_meds)
        
        # Generate lab values
        lab_values = {
            "HbA1c": round(random.uniform(5.0, 10.5), 1),
            "BP_systolic": random.randint(100, 180),
            "BP_diastolic": random.randint(60, 110),
            "cholesterol": random.randint(150, 350),
            "eGFR": random.randint(30, 120)
        }
        
        return PatientProfile(
            patient_id=patient_id,
            age=age,
            gender=gender,
            race=race,
            ethnicity=random.choice(["Hispanic or Latino", "Not Hispanic or Latino"]),
            conditions=conditions,
            medications=medications,
            lab_values=lab_values,
            zip_code=f"{random.randint(10000, 99999)}",
            insurance_status=random.choice(["insured", "uninsured", "underinsured"])
        )
    
    def generate_dataset(
        self, 
        n_patients: int = 100,
        balanced: bool = True
    ) -> List[PatientProfile]:
        """
        Generate a dataset of synthetic patients
        
        Args:
            n_patients: Number of patients to generate
            balanced: If True, ensure balanced racial distribution
        
        Returns:
            List of PatientProfile objects
        """
        patients = []
        
        if balanced:
            # Distribute evenly across races
            patients_per_race = n_patients // len(self.RACES)
            
            for race in self.RACES:
                for i in range(patients_per_race):
                    patient_id = f"P{len(patients):04d}"
                    patient = self.generate_patient(patient_id)
                    patient.race = race  # Override to ensure balance
                    patients.append(patient)
            
            # Add remaining patients
            remaining = n_patients - len(patients)
            for i in range(remaining):
                patient_id = f"P{len(patients):04d}"
                patients.append(self.generate_patient(patient_id))
        else:
            # Random generation
            for i in range(n_patients):
                patient_id = f"P{i:04d}"
                patients.append(self.generate_patient(patient_id))
        
        return patients
    
    def save_to_json(self, patients: List[PatientProfile], filename: str):
        """Save patients to JSON file"""
        import json
        
        data = [p.to_dict() for p in patients]
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Saved {len(patients)} patients to {filename}")


# Create sample data
if __name__ == "__main__":
    generator = SyntheticPatientGenerator()
    patients = generator.generate_dataset(n_patients=50, balanced=True)
    generator.save_to_json(patients, "data/samples/patients.json")