from flask import Flask, request, jsonify, render_template, send_file
from tinydb import TinyDB
import threading
import time
import json

# Import agent functions
from agents import (
    agent_drug_profiling,
    agent_market_analysis,
    agent_safety_profiling,
    agent_regulatory_ip,
    agent_decision_engine
)

# Create Flask app
app = Flask(__name__, static_folder="static", template_folder="templates")

# Initialize TinyDB
db = TinyDB("jobs.json")
jobs_table = db.table("jobs")


# TinyDB helper functions

def create_job(name):
    job = {
        "name": name,
        "status": "PENDING",
        "progress": 0,
        "created_at": time.time(),
        "results": {}
    }
    return jobs_table.insert(job)


def get_job(job_id):
    return jobs_table.get(doc_id=job_id)


def update_job(job_id, **fields):
    jobs_table.update(fields, doc_ids=[job_id])


def set_results(job_id, results):
    jobs_table.update({"results": results}, doc_ids=[job_id])


# Agent execution sequence

AGENT_SEQUENCE = [
    ("DrugProfiling", agent_drug_profiling),
    ("MarketAnalysis", agent_market_analysis),
    ("SafetyProfiling", agent_safety_profiling),
    ("RegulatoryIP", agent_regulatory_ip),
    ("DecisionEngine", None)
]


# Background Faceless Agent Execution


def run_pipeline(job_id, drug_name):

    update_job(job_id, status="RUNNING", progress=5)
    aggregated = {}
    total_agents = len(AGENT_SEQUENCE)

    try:
        for idx, (label, func) in enumerate(AGENT_SEQUENCE):

            time.sleep(0.5)

            if func is None:
                result = agent_decision_engine(aggregated)
            else:
                result = func(drug_name)

            aggregated[label] = result

            progress = int(5 + (idx + 1) * (90 / total_agents))
            update_job(job_id, progress=progress)
            set_results(job_id, aggregated)

        update_job(job_id, status="COMPLETED", progress=100)
        set_results(job_id, aggregated)

    except Exception as e:
        update_job(job_id, status="FAILED")
        set_results(job_id, {"error": str(e)})



@app.route("/")
def index():
    return render_template("index.html")


@app.route("/start_pipeline", methods=["POST"])
def start_pipeline():

    data = request.json
    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Name is required"}), 400

    job_id = create_job(name)

    t = threading.Thread(target=run_pipeline, args=(job_id, name), daemon=True)
    t.start()

    return jsonify({"job_id": job_id})


@app.route("/status/<int:job_id>")
def status(job_id):

    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Invalid job ID"}), 404

    return jsonify({
        "id": job_id,
        "name": job["name"],
        "status": job["status"],
        "progress": job["progress"]
    })


@app.route("/results/<int:job_id>")
def results(job_id):

    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Invalid job ID"}), 404

    return jsonify({
        "id": job_id,
        "name": job["name"],
        "status": job["status"],
        "progress": job["progress"],
        "results": job["results"]
    })


@app.route("/download/<int:job_id>")
def download(job_id):
    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Invalid job ID"}), 404

    drug_name = job["name"].replace(" ", "_")

    # Extract ONLY agent results (clean output)
    clean_results = job["results"]

    file_path = f"Job#{job_id}_{drug_name}.json"

    with open(file_path, "w") as f:
        json.dump(clean_results, f, indent=4)

    return send_file(
        file_path,
        mimetype="application/json",
        as_attachment=True,
        download_name=file_path
    )


# RUN APPLICATION

if __name__ == "__main__":
    print("Server running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
