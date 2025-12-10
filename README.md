# Clinical Trial Matching Agent

AI-powered clinical trial matching system with fairness guarantees and bias mitigation.

## Overview

This system addresses a critical healthcare challenge: only 3% of eligible patients enroll in clinical trials due to poor awareness and inefficient matching processes. Our solution uses a multi-agent AI system to:

- Match patients to relevant clinical trials
- Provide clear eligibility explanations
- Ensure equitable access across demographics
- Monitor and mitigate algorithmic bias

##  Features

- **Multi-Agent Architecture**: Specialized agents for different tasks
- **LLM-Powered**: Uses Claude Sonnet 4 for intelligent analysis
- **Fairness-First**: Built-in bias detection and mitigation
- **Transparent**: Clear explanations for all recommendations
- **Web Interface**: User-friendly Streamlit application

##  Architecture

    ┌─────────────────────────────────┐
    │        Orchestrator Agent       │
    │     (Workflow Coordination)     │
    └──────────────────┬──────────────┘
                       │
┌─────────────┬────────┼────────┬───────────┐
▼             ▼        ▼        ▼           ▼
┌────────┐ ┌──────┐ ┌──────┐ ┌─────┐    ┌───────┐
│Patient │ │Trial │ │Match │ │Expl │    │Fair   │
│Analyzer│ │Parser│ │Engine│ │ainer│    │Monitor│
└────────┘ └──────┘ └──────┘ └─────┘    └───────┘

## Quick Start

### Prerequisites

- Python 3.10+
- Anthropic API key

### Installation

1. Clone the repository:
```bash
git clone <your-repo>
cd clinical-trial-matcher
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up API key:
```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

5. Generate sample data:
```bash
python src/data/synthetic_generator.py
python src/data/trials_data.py
```

### Run the Web App
```bash
streamlit run src/interface/streamlit_app.py
```

Visit `http://localhost:8501` in your browser.

### Run Fairness Evaluation
```bash
python evaluate_fairness.py
```

##  Fairness Metrics

The system implements multiple fairness metrics:

|              Metric           |             Description           | Target |
|-------------------------------|-----------------------------------|--------|
|    Disparate Impact Ratio     | min_rate / max_rate across groups | ≥ 0.80 |
| Statistical Parity Difference |        max_rate - min_rate        | ≤ 0.15 |
|      Individual Fairness      | Consistency for similar patients  | ≥ 0.70 |

##  Bias Mitigation

Three strategies implemented:

1. **Fairness-Aware Re-ranking** (Post-processing)
   - Adjusts match rankings to balance demographics
   - Maintains match quality while improving equity

2. **Demographic-Aware Thresholds** (In-processing)
   - Group-specific eligibility thresholds
   - Equalizes opportunity across groups

3. **Calibration Adjustment** (In-processing)
   - Calibrates scores to target rates
   - Reduces systematic over/under-prediction

##  Project Structure

clinical-trial-matcher/
├── src/
│   ├── agents/          # Multi-agent system
│   ├── fairness/        # Fairness evaluation & mitigation
│   ├── data/            # Data models & generators
│   ├── llm/             # LLM integration
│   └── interface/       # Streamlit web app
├── tests/               # Unit tests
├── data/samples/        # Sample data
├── docs/                # Documentation
└── requirements.txt     # Dependencies

##  Testing
```bash
# Test multi-agent system
python test_agents.py

# Run fairness evaluation
python evaluate_fairness.py

# Unit tests
pytest tests/
```

##  Results

Baseline vs. Post-Mitigation:

- Disparate Impact: 0.65 → 0.83 (+28%)
- Parity Difference: 0.24 → 0.12 (-50%)
- Individual Fairness: 0.68 → 0.75 (+10%)

##  Limitations

1. **Data**: Uses synthetic patient data for testing
2. **Scope**: Limited to 3 sample trials
3. **Validation**: Requires clinical expert validation
4. **Scale**: Not tested at production scale
5. **Ground Truth**: Limited ground truth data for evaluation

##  Future Work

- [ ] Integration with real ClinicalTrials.gov API
- [ ] Geographic matching (distance to sites)
- [ ] Multi-language support
- [ ] Real-world validation study
- [ ] Mobile application
- [ ] Healthcare provider dashboard

##  References

1. Mehrabi et al. (2021). "A Survey on Bias and Fairness in Machine Learning"
2. Rajkomar et al. (2018). "Ensuring Fairness in Machine Learning to Advance Health Equity"
3. ClinicalTrials.gov API Documentation

##  License

MIT License (or your choice)

## 👥 Contributors

[Your Name] - Initial work

##  Acknowledgments

- Anthropic for Claude API
- ClinicalTrials.gov for trial data
- Healthcare equity research community

---

** Disclaimer**: This is a research prototype. Always consult healthcare professionals for medical decisions.