import os
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from evalx.core.config import EvalConfig, ModelConfig, TaskConfig, EvaluatorConfig
from evalx.core.pipeline import Pipeline
from evalx.models.groq import GroqModel
from evalx.datasets.json_dataset import JSONDataset
from evalx.evaluators.accuracy import AccuracyEvaluator
from evalx.evaluators.latency import LatencyEvaluator

# Ensure we have an API key or mock it for testing if permitted (though Groq needs real key usually)
if "GROQ_API_KEY" not in os.environ:
    print("Error: GROQ_API_KEY environment variable not found.")
    print("Please set it to run this verification.")
    sys.exit(1)

def main():
    # 1. Define Configuration
    config = EvalConfig(
        models=[
            ModelConfig(
                name="llama3-8b-8192",
                provider="groq",
                parameters={"temperature": 0.1, "max_tokens": 50}
            )
        ],
        tasks=[
            TaskConfig(
                name="trivia_groq",
                dataset_path="examples/advanced_data.jsonl",
                description="Trivia questions with Groq"
            )
        ],
        evaluators=[
            EvaluatorConfig(name="accuracy", type="accuracy", parameters={"match_type": "contains"}),
            EvaluatorConfig(name="latency", type="latency", parameters={})
        ]
    )

    # 2. Initialize Pipeline
    pipeline = Pipeline(config)

    # 3. Register Components
    # For this script we manually register the Groq model
    # In a full plugin system, this would be auto-discovered
    pipeline.register_model("llama3-8b-8192", GroqModel(config.models[0]))
    
    # Register dataset
    dataset = JSONDataset(config.tasks[0])
    dataset.load()
    pipeline.register_dataset("trivia_groq", dataset)
    
    # Register evaluators
    pipeline.register_evaluator("accuracy", AccuracyEvaluator(config.evaluators[0]))
    pipeline.register_evaluator("latency", LatencyEvaluator(config.evaluators[1]))

    # 4. Run Evaluation
    print("Starting Groq Evaluation...")
    results = pipeline.run()

    # 5. Output Results
    print("\n--- Evaluation Results ---")
    for key, val in results.items():
        print(f"{key}: {val}")
        
    # Check for success
    if "accuracy" in results and "latency" in results:
        print("\nVerification Success! Groq model generated responses and metrics were calculated.")
    else:
        print("\nVerification Failed. Missing metrics.")

if __name__ == "__main__":
    main()
