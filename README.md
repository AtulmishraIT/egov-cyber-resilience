# E-Governance Cyber Resilience

Threat prioritisation model and incident response exercise metrics for e-governance services.

## Contents
- `src/risk_model.py` - Likelihood x Impact scoring, equal-weight check and 10,000-trial sensitivity test
- `src/ir_metrics.py` - response metrics computed from the exercise timeline
- `src/charts.py` - generates every figure used in the reports
- `data/` - risk ratings, simulated incident timeline and results
- `reports/` - Week 2 (threat landscape) and Week 3 (incident response) reports

## Run
    pip install -r requirements.txt
    python3 src/risk_model.py
    python3 src/ir_metrics.py
    python3 src/charts.py

To try other assumptions, edit the ratings in `data/risk_register.csv` and run the scripts again.
The Word reports are static and do not update from the data.

## Note
The incident scenario is fictional. Risk ratings are judgements for learning and planning, not an audit.
"# egov-cyber-resilience" 
