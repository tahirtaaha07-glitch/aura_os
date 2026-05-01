from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import csv
import os
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

LOG_FILE = "school_attendance.csv"
# NEW: This file will save student names so they don't disappear
MASTER_FILE = "student_master_list.json" 

# Initialize Files
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Class", "Section", "ID", "Date", "Time"])

# Load students from file on startup so they aren't "Unknown"
def load_students():
    if os.path.exists(MASTER_FILE):
        with open(MASTER_FILE, 'r') as f:
            return json.load(f)
    return {}

registered_students = load_students()

def save_students():
    with open(MASTER_FILE, 'w') as f:
        json.dump(registered_students, f)

@app.post("/register")
async def register(data: dict):
    qrid = data.get("qrid")
    registered_students[qrid] = {
        "name": data.get("name"),
        "class": data.get("class"),
        "section": data.get("section")
    }
    save_students() # Save to disk immediately
    return {"status": "success", "total_reg": len(registered_students)}

@app.post("/scan/{qrid}")
async def scan(qrid: str):
    student = registered_students.get(qrid)
    if not student:
        # Check if it's a legacy scan from a previous session
        return {"status": "error", "message": "ID NOT REGISTERED - PLEASE RE-REGISTER"}
        
    now = datetime.now()
    today, time = now.strftime("%Y-%m-%d"), now.strftime("%I:%M %p")

    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([student['name'], student['class'], student['section'], qrid, today, time])
        
    return {"status": "success", "message": f"Welcome, {student['name']}"}

@app.get("/logs")
async def get_logs():
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            logs = list(csv.DictReader(f))
    return {"logs": logs, "total_registered": len(registered_students)}

@app.delete("/delete-log/{index}")
async def delete_log(index: int):
    rows = []
    with open(LOG_FILE, 'r') as f:
        rows = list(csv.reader(f))
    
    if 0 < index < len(rows):
        removed = rows.pop(index)
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        return {"status": "deleted", "name": removed[0]}
    raise HTTPException(status_code=404, detail="Log not found")