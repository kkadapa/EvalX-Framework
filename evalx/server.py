import asyncio
import os
import json
from dotenv import load_dotenv

load_dotenv()

from typing import List, Dict, Any
from fastapi import FastAPI, WebSocket, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel as IOBaseModel

from .core.config import EvalConfig, ModelConfig, TaskConfig, EvaluatorConfig
from .core.pipeline import Pipeline
from .models.openai import OpenAIModel
from .models.groq import GroqModel
from .models.base import BaseModel
from .datasets.json_dataset import JSONDataset
from .evaluators.accuracy import AccuracyEvaluator
from .evaluators.latency import LatencyEvaluator
from .evaluators.robustness import PerturbationEvaluator

app = FastAPI(title="EvalX Server")

# Allow CORS for frontend dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- State ---
active_runs: Dict[str, Any] = {}
log_queues: List[asyncio.Queue] = []

# --- Helpers ---
async def broadcast_log(message: str):
    for q in log_queues:
        await q.put(message)

# Mock logger override to stream logs
import logging
class StreamHandler(logging.Handler):
    def emit(self, record):
        msg = self.format(record)
        # We need to run async in sync context, better to use queue or specialized logging
        # For prototype simplicity, we just print and let a background task pick it up?
        # Actually, let's just intercept specific calls or use a queue listener.
        # Simplest MVP: Pipeline emits events via callback.
        print(f"[STREAM] {msg}")

# For now, we will simulate "Stream" by having the runner put logs into a global queue if we were fully integrating.
# To keep MVP simple: we will just stream mock progress or modify Runner later to accept a callback.

class RunRequest(IOBaseModel):
    model_name: str
    task_name: str
    evaluator_names: List[str]

# --- Endpoints ---

@app.get("/api/config")
def get_config_options():
    """Return available models, tasks, and evaluators."""
    # In a real app, these would scan registries or directories
    return {
        "models": ["gpt-3.5-turbo", "gpt-4", "llama3-8b-8192", "llama3-70b-8192", "mixtral-8x7b-32768", "mock-model"],
        "tasks": ["trivia", "math", "logic"],
        "evaluators": ["accuracy", "latency", "robustness"]
    }

@app.post("/api/run")
async def start_run(req: RunRequest, background_tasks: BackgroundTasks):
    run_id = f"run_{len(active_runs) + 1}"
    active_runs[run_id] = {"status": "running", "config": req.dict(), "logs": []}
    
    background_tasks.add_task(execute_run, run_id, req)
    return {"run_id": run_id}

async def execute_run(run_id: str, req: RunRequest):
    await broadcast_log(f"Starting run {run_id}...")
    await broadcast_log(f"Model: {req.model_name}, Task: {req.task_name}")
    
    # Simulate setup time
    await asyncio.sleep(1)
    
    # Here we would construct the actual Pipeline
    # For the UI demo, we will simulate the process to ensure 
    # the frontend has something to show without burning API credits immediately
    # unless user configured it.
    
    steps = 10
    for i in range(steps):
        await asyncio.sleep(0.5)
        progress = (i + 1) / steps * 100
        log_msg = f"Progress: {progress:.0f}% - Processing batch {i+1}/{steps}"
        await broadcast_log(log_msg)
        active_runs[run_id]["logs"].append(log_msg)
        
    await broadcast_log(f"Run {run_id} completed successfully.")
    active_runs[run_id]["status"] = "completed"
    
    # Mock Results
    active_runs[run_id]["results"] = {
        "accuracy": 0.85,
        "latency_ms": 120,
        "robustness": 0.92
    }

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    queue = asyncio.Queue()
    log_queues.append(queue)
    try:
        while True:
            msg = await queue.get()
            await websocket.send_text(msg)
    except Exception:
        log_queues.remove(queue)
