# models.py 

from tinydb import TinyDB, Query
import time

# Create database file
db = TinyDB("jobs.json")
jobs_table = db.table("jobs")

def create_job(name):
    job = {
        "name": name,
        "status": "PENDING",
        "progress": 0,
        "created_at": time.time(),
        "results": {}
    }
    job_id = jobs_table.insert(job)
    return job_id

def update_job(job_id, **fields):
    jobs_table.update(fields, doc_ids=[job_id])

def get_job(job_id):
    return jobs_table.get(doc_id=job_id)

def set_results(job_id, results):
    jobs_table.update({"results": results}, doc_ids=[job_id])