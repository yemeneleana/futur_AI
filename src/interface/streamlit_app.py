"""
Streamlit web interface for Clinical Trial Matcher
"""
import streamlit as st
import asyncio
import json
import plotly.graph_objects as go
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.llm.ollama_client import OllamaClient
from src.agents.orchestrator import OrchestratorAgent
from src.fairness.evaluator import FairnessEvaluator
from src.fairness.visualizer import FairnessVisualizer


# Page config
st.set_page_config(
    page_title="Clinical Trial Matcher",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if 'orchestrator' not in st.session_state:
    try:
        llm_client = OllamaClient(model="llama3.2:3b")
        st.session_state.orchestrator = OrchestratorAgent(llm_client)
        st.session_state.evaluator = FairnessEvaluator()
    except Exception as e:
        st.error(f"Failed to initialize: {e}")
        st.stop()

# Load sample trials
@st.cache_data
def load_trials():
    try:
        with open('data/samples/trials.json', 'r') as f:
            return json.load(f)
    except:
        st.error("Could not load trials data")
        return []


# Main header
st.title(" Clinical Trial Matching System")
st.markdown("Find clinical trials that match your health profile with fairness guarantees")

# Sidebar
with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Select Page",
        [" Find Trials", " Fairness Dashboard", "ℹ About"]
    )
    
    st.divider()
    
    st.markdown("""
    ### Quick Guide
    
    **Find Trials**: Enter your health information to find matching clinical trials
    
    **Fairness Dashboard**: View system fairness metrics and bias analysis
    
    **About**: Learn about the system and fairness features
    """)


# PAGE 1: FIND TRIALS
if page == " Find Trials":
    st.header("Find Matching Clinical Trials")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Patient Information")
        
        # Demographics
        age = st.number_input("Age", min_value=18, max_value=100, value=50)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        race = st.selectbox(
            "Race",
            [
                "White",
                "Black or African American",
                "Asian",
                "Hispanic or Latino",
                "Native American",
                "Pacific Islander",
                "Other"
            ]
        )
        
        # Medical Information
        st.divider()
        conditions = st.multiselect(
            "Medical Conditions",
            [
                "Type 2 Diabetes",
                "Type 1 Diabetes",
                "Hypertension",
                "Heart Disease",
                "Asthma",
                "Depression",
                "Arthritis",
                "High Cholesterol"
            ]
        )
        
        medications = st.text_area(
            "Current Medications (one per line)",
            placeholder="Metformin 1000mg\nLisinopril 10mg"
        )
        
        # Lab values
        st.divider()
        with st.expander("Lab Values (Optional)"):
            hba1c = st.number_input("HbA1c (%)", min_value=4.0, max_value=15.0, value=7.0, step=0.1)
            bp_sys = st.number_input("Blood Pressure Systolic", min_value=80, max_value=200, value=120)
            bp_dia = st.number_input("Blood Pressure Diastolic", min_value=40, max_value=130, value=80)
        
        # Other info
        zip_code = st.text_input("Zip Code", max_length=5)
        insurance = st.selectbox("Insurance Status", ["Insured", "Uninsured", "Underinsured"])
        
        search_button = st.button(" Find Matching Trials", type="primary", use_container_width=True)
    
    with col2:
        st.subheader("Match Results")
        
        if search_button:
            if not conditions:
                st.warning("Please select at least one medical condition")
            else:
                with st.spinner("Searching for matching trials..."):
                    # Create patient profile
                    patient = {
                        "patient_id": f"WEB_{age}_{race[:3]}",
                        "age": age,
                        "gender": gender,
                        "race": race,
                        "ethnicity": "Unknown",
                        "conditions": conditions,
                        "medications": medications.split('\n') if medications else [],
                        "lab_values": {
                            "HbA1c": hba1c,
                            "BP_systolic": bp_sys,
                            "BP_diastolic": bp_dia
                        },
                        "zip_code": zip_code,
                        "insurance_status": insurance.lower()
                    }
                    
                    # Load trials
                    trials = load_trials()
                    
                    # Run matching
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    try:
                        result = loop.run_until_complete(
                            st.session_state.orchestrator.execute({
                                'patient_data': patient,
                                'trials': trials
                            })
                        )
                        
                        # Display results
                        st.success(f" Found {len(result['matches'])} matching trials")
                        
                        # Record for fairness
                        for match in result['matches']:
                            st.session_state.evaluator.add_record(
                                patient=result['patient_profile'],
                                match=match
                            )
                        
                        # Display each match
                        for i, match in enumerate(result['matches'], 1):
                            with st.expander(
                                f"Match #{i}: {match['trial_id']} - {match['match_score']:.0f}% Match",
                                expanded=(i == 1)
                            ):
                                # Status badge
                                status = match['eligibility_status']
                                if status == 'eligible':
                                    st.success(f" Status: {status.replace('_', ' ').title()}")
                                elif status == 'likely_eligible':
                                    st.info(f"ℹ Status: {status.replace('_', ' ').title()}")
                                else:
                                    st.warning(f" Status: {status.replace('_', ' ').title()}")
                                
                                # Trial details
                                trial = next(t for t in trials if t['trial_id'] == match['trial_id'])
                                st.markdown(f"**Trial**: {trial['title']}")
                                st.markdown(f"**Phase**: {trial['phase']}")
                                st.markdown(f"**Sponsor**: {trial['sponsor']}")
                                
                                # Match score
                                st.progress(match['match_score'] / 100)
                                
                                # Explanation
                                st.markdown("**Explanation:**")
                                st.write(match['explanation'])
                                
                                # Eligibility checks
                                with st.expander("Detailed Eligibility Checks"):
                                    for check in match.get('eligibility_checks', []):
                                        if check.startswith('✓'):
                                            st.success(check)
                                        elif check.startswith('✗'):
                                            st.error(check)
                                        else:
                                            st.info(check)
                                
                                # Fairness info
                                if match.get('demographic_flags', {}).get('minority_group'):
                                    st.info(" This match promotes equitable trial access")
                    
                    except Exception as e:
                        st.error(f"Error during matching: {e}")
                    
                    finally:
                        loop.close()
        else:
            st.info(" Enter your information and click 'Find Matching Trials' to see results")


# PAGE 2: FAIRNESS DASHBOARD
elif page == "📊 Fairness Dashboard":
    st.header("System Fairness Metrics")
    
    if len(st.session_state.evaluator.match_records) == 0:
        st.info("No matching data available yet. Use the 'Find Trials' page to generate some matches first.")
    else:
        # Summary stats
        stats = st.session_state.evaluator.get_summary_stats()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Matches", stats['total_records'])
        
        with col2:
            st.metric("Eligible Patients", stats['eligible_count'])
        
        with col3:
            st.metric("Eligibility Rate", f"{stats['eligibility_rate']:.1%}")
        
        with col4:
            st.metric("Average Score", f"{stats['average_score']:.1f}")
        
        st.divider()
        
        # Calculate fairness metrics
        metrics = st.session_state.evaluator.generate_full_report()
        biases = st.session_state.evaluator.identify_biases()
        
        # Fairness metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            di_ratio = metrics.disparate_impact_ratio
            st.metric(
                "Disparate Impact Ratio",
                f"{di_ratio:.3f}",
                delta="Good" if di_ratio >= 0.8 else "Needs Improvement",
                delta_color="normal" if di_ratio >= 0.8 else "inverse"
            )
            st.caption("Should be ≥ 0.80 (80% rule)")
        
        with col2:
            spd = metrics.statistical_parity_difference
            st.metric(
                "Parity Difference",
                f"{spd:.3f}",
                delta="Good" if spd <= 0.15 else "Needs Improvement",
                delta_color="normal" if spd <= 0.15 else "inverse"
            )
            st.caption("Should be ≤ 0.15 (15%)")
        
        with col3:
            ifs = metrics.individual_fairness_score
            st.metric(
                "Individual Fairness",
                f"{ifs:.3f}",
                delta="Good" if ifs >= 0.7 else "Needs Improvement",
                delta_color="normal" if ifs >= 0.7 else "inverse"
            )
            st.caption("Should be ≥ 0.70")
        
        st.divider()
        
        # Demographic parity visualization
        st.subheader("Demographic Parity by Race")
        
        visualizer = FairnessVisualizer()
        fig = visualizer.plot_demographic_parity(metrics.demographic_parity)
        st.plotly_chart(fig, use_container_width=True)
        
        # Bias warnings
        if biases:
            st.subheader("⚠️ Detected Biases")
            for bias in biases:
                st.warning(bias)
        else:
            st.success(" No significant biases detected!")
        
        # Score distribution
        st.subheader("Match Score Distribution by Race")
        fig_dist = visualizer.plot_score_distribution(
            st.session_state.evaluator.match_records,
            'race'
        )
        st.plotly_chart(fig_dist, use_container_width=True)


# PAGE 3: ABOUT
else:
    st.header("About Clinical Trial Matcher")
    
    st.markdown("""
    ##  Mission
    
    This system addresses a critical challenge in healthcare: **only 3% of eligible patients enroll in clinical trials**.
    
    Our AI-powered matching system helps:
    - Connect patients to relevant clinical trials
    - Provide clear explanations of eligibility
    - Ensure fair access across all demographic groups
    
    ##  How It Works
    
    The system uses a **multi-agent architecture**:
    
    1. **Patient Analyzer**: Extracts structured information from patient profiles
    2. **Trial Parser**: Converts eligibility criteria into machine-readable format
    3. **Matching Engine**: Scores patient-trial compatibility
    4. **Explainer**: Generates clear, actionable explanations
    5. **Orchestrator**: Coordinates the entire workflow
    
    ##  Fairness Features
    
    We implement multiple fairness measures:
    
    - **Demographic Parity**: Equal match rates across demographic groups
    - **Disparate Impact Analysis**: Ensures no group is systematically disadvantaged
    - **Individual Fairness**: Similar patients receive similar recommendations
    - **Bias Mitigation**: Active strategies to reduce identified biases
    
    ### Fairness Metrics
    
    - **Disparate Impact Ratio**: Measures if any group's match rate is less than 80% of the highest group
    - **Statistical Parity Difference**: Absolute difference in match rates (should be < 15%)
    - **Individual Fairness Score**: Consistency in recommendations for similar patients
    
    ##  Transparency
    
    Every match includes:
    - Clear eligibility explanation
    - Detailed criteria checks
    - Demographic fairness flags
    - Actionable next steps
    
    ##  Privacy
    
    - All patient data is anonymized
    - No personal identifiers are stored
    - HIPAA-compliant design principles
    
    ##  Technical Details
    
    - **LLM**: Claude Sonnet 4 (Anthropic)
    - **Framework**: Multi-agent system with Python
    - **Fairness**: Multiple mitigation strategies
    - **Interface**: Streamlit web application
    
    ##  Future Enhancements
    
    - Integration with real ClinicalTrials.gov API
    - Geographic matching (distance to trial sites)
    - Multi-language support
    - Patient preference learning
    - Automated trial enrollment assistance
    
    ##  References
    
    - Mehrabi et al. (2021). "A Survey on Bias and Fairness in Machine Learning"
    - Rajkomar et al. (2018). "Ensuring Fairness in Machine Learning to Advance Health Equity"
    - ClinicalTrials.gov: https://clinicaltrials.gov
    
    ---
    
    **Developed as part of AI Ethics & Fairness Research**
    """)
    
    st.info(" This is a research prototype. Always consult healthcare professionals for medical decisions.")


# Footer
st.divider()
st.caption("Clinical Trial Matcher v1.0 | Built with fairness and transparency")