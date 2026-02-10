import sys
import os

# Ensure evalx is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from evalx.core.config import EvalConfig, ModelConfig, TaskConfig, EvaluatorConfig
from evalx.core.pipeline import Pipeline
from evalx.models.base import BaseModel
from evalx.datasets.base import BaseDataset
from evalx.evaluators.accuracy import AccuracyEvaluator
from evalx.reports.html_report import HTMLReportGenerator
from typing import List, Dict, Any

# --- Mock Implementations for Verification ---

class MockModel(BaseModel):
    def generate(self, prompts: List[str], **kwargs) -> List[str]:
        # Simple determinant mock: if prompt is "2+2", return "4"
        responses = []
        for p in prompts:
            if "capital of france" in p.lower():
                responses.append("Paris")
            elif "2+2" in p:
                responses.append("4")
            else:
                responses.append("Unknown")
        return responses

class MockDataset(BaseDataset):
    def __init__(self, config):
        super().__init__(config)
        self.data = []

    def load(self):
        self.data = [
            {"prompt": "What is the capital of France?", "reference": "Paris"},
            {"prompt": "What is 2+2?", "reference": "4"},
            {"prompt": "What is the capital of Germany?", "reference": "Berlin"}, # Will fail (mock model returns Unknown)
        ]
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        return self.data[idx]

# --- Main Verification Run ---

if __name__ == "__main__":
    # 1. Define Config
    config = EvalConfig(
        run_name="verification_run",
        models=[ModelConfig(model_name="mock-model", model_type="custom")],
        tasks=[TaskConfig(name="mock-task", dataset_name="mock-v1")],
        evaluators=[EvaluatorConfig(name="accuracy", parameters={"mode": "exact", "ignore_case": True})],
        output_dir="output"
    )

    # 2. Setup Pipeline
    pipeline = Pipeline(config)
    
    # 3. Register Components
    pipeline.register_model("mock-model", MockModel(config.models[0]))
    pipeline.register_dataset("mock-task", MockDataset(config.tasks[0]))
    pipeline.register_evaluator("accuracy", AccuracyEvaluator(config.evaluators[0]))
    
    # 4. Run
    print("Running Pipeline...")
    results = pipeline.run()
    
    # 5. Generate Report
    print("Generating Report...")
    report_gen = HTMLReportGenerator(config.output_dir)
    report_path = report_gen.generate(results, "verification_report.html")
    
    print(f"Success! Report saved to: {report_path}")
    
    # Validate core metrics
    metrics = results.get("mock-model_mock-task", {}).get("metrics", {}).get("accuracy", {})
    acc = metrics.get("accuracy", 0.0)
    print(f"Accuracy: {acc}")
    
    if acc > 0:
        exit(0)
    else:
        print("Verification Failed: Accuracy should be > 0")
        exit(1)
