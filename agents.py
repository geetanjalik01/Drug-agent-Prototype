# agents.py
"""
Simulated agents. Replace the internals with real model calls / API calls.
Each function takes (name) and returns a dict result. Simulate time with sleep.
"""

import time
import random

def agent_drug_profiling(name):
    # Simulate fetching known properties, targets, literature snippets
    time.sleep(1.0)
    return {
        "agent": "DrugProfiling",
        "name": name,
        "summary": f"Simulated profiling for {name}. Top predicted targets: EGFR, BRAF",
        "predicted_properties": {
            "MW": round(250 + random.random()*300, 1),
            "logP": round(-1 + random.random()*6, 2)
        },
        "confidence": round(0.7 + random.random()*0.25, 2)
    }

def agent_market_analysis(name):
    # Simulate opportunity scoring
    time.sleep(0.8)
    return {
        "agent": "MarketAnalysis",
        "total_addressable_market": f"${round(500 + random.random()*2500, 1)}M",
        "competitive_landscape": "Few competitors; opportunity in niche oncology indication",
        "opportunity_score": round(random.uniform(0.4, 0.95), 2)
    }

def agent_safety_profiling(name):
    # Simulate safety predictions
    time.sleep(1.1)
    return {
        "agent": "SafetyProfiling",
        "predicted_adrs": ["liver enzyme elevation (low)", "GI upset (medium)"],
        "toxicity_score": round(random.uniform(0.0, 0.9), 2),
    }

def agent_regulatory_ip(name):
    # Simulate regulatory & IP analysis
    time.sleep(0.6)
    return {
        "agent": "RegulatoryIP",
        "patent_risk": "Moderate",
        "regulatory_path": "505(b)(2)-like / accelerated pathway likely",
        "key_patents_found": ["WO2021xxxx", "US2019yyyy"]
    }

def agent_decision_engine(aggregated):
    # aggregated is dict with previous outputs; returns top decision
    time.sleep(0.6)
    # simple scoring combining opportunity and toxicity
    opp = aggregated.get("MarketAnalysis", {}).get("opportunity_score", 0.5)
    tox = aggregated.get("SafetyProfiling", {}).get("toxicity_score", 0.5)
    score = round(opp * (1.0 - tox), 2)
    return {
        "agent": "DecisionEngine",
        "final_score": score,
        "recommendation": "Proceed to preclinical profiling" if score > 0.3 else "Hold, need more data",
    }