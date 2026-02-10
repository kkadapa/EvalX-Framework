import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from evalx.core.config import EvalConfig, ModelConfig, TaskConfig, EvaluatorConfig
from evalx.core.pipeline import Pipeline
from evalx.models.base import BaseModel
from evalx.models.openai import OpenAIModel
from evalx.datasets.json_dataset import JSONDataset
from evalx.evaluators.accuracy import AccuracyEvaluator
from evalx.evaluators.latency import LatencyEvaluator
from evalx.evaluators.robustness import PerturbationEvaluator
from evalx.reports.html_report import HTMLReportGenerator

# Mock OpenAI Model if no key present for testing
class MockOpenAIModel(BaseModel):
    def generate(self, prompts, **kwargs):
        time.sleep(0.1) # Simulate latency
        return ["Paris", "4", "Shakespeare"][:len(prompts)]

if __name__ == "__main__":
    # Check for API key
    if "OPENAI_API_KEY" not in os.environ:
        print("Warning: OPENAI_API_KEY not found. Using MockModel for verification.")
        ModelClass = MockOpenAIModel
    else:
        ModelClass = OpenAIModel

    dataset_path = os.path.join(os.path.dirname(__file__), "advanced_data.jsonl")
    
    config = EvalConfig(
        run_name="advanced_run",
        models=[ModelConfig(model_name="gpt-3.5-turbo", model_type="openai")],
        tasks=[TaskConfig(name="trivia", dataset_path=dataset_path)],
        evaluators=[
            EvaluatorConfig(name="accuracy"),
            EvaluatorConfig(name="latency"),
            EvaluatorConfig(name="robustness")
        ],
        output_dir="output"
    )

    pipeline = Pipeline(config)
    
    # Register components
    # Logic to use real or mock model
    model_instance = ModelClass(config.models[0]) if ModelClass == OpenAIModel else MockOpenAIModel(config.models[0])
    
    pipeline.register_model("gpt-3.5-turbo", model_instance)
    pipeline.register_dataset("trivia", JSONDataset(config.tasks[0]))
    pipeline.register_evaluator("accuracy", AccuracyEvaluator(config.evaluators[0]))
    pipeline.register_evaluator("latency", LatencyEvaluator(config.evaluators[1]))
    pipeline.register_evaluator("robustness", PerturbationEvaluator(config.evaluators[2]))

    print("Running Advanced Evaluation...")
    results = pipeline.run()
    
    print("Generating Report...")
    report_gen = HTMLReportGenerator(config.output_dir)
    report_path = report_gen.generate(results, "advanced_report.html")
    
    print(f"Report saved to {report_path}")
    
    # Check metrics
    metrics = results["gpt-3.5-turbo_trivia"]["metrics"]
    print("Metrics:", metrics)
    
    if "latency" in metrics and "accuracy" in metrics:
        print("Verification Success!")
    else:
        print("Verification Failed: Missing metrics.")
        exit(1)
