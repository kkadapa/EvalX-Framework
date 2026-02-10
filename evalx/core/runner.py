import pandas as pd
from typing import List, Dict, Any
from tqdm import tqdm
from ..models.base import BaseModel
from ..datasets.base import BaseDataset
from ..evaluators.base import BaseEvaluator
from ..utils.logging import get_logger

logger = get_logger("evalx.runner")

class Runner:
    """
    Executes an evaluation run for a single model and dataset.
    """
    
    def __init__(self, model: BaseModel, dataset: BaseDataset, evaluators: List[BaseEvaluator]):
        self.model = model
        self.dataset = dataset
        self.evaluators = evaluators

    def run(self) -> Dict[str, Any]:
        """
        Run the evaluation.
        
        Returns:
            Dictionary containing metrics and detailed results.
        """
        logger.info(f"Starting run: Model={self.model.name}, Dataset=Dataset")
        
        # Load dataset
        self.dataset.load()
        
        # Prepare inputs
        inputs = [item['prompt'] for item in self.dataset]
        references = [item['reference'] for item in self.dataset]
        
        # Generate predictions
        logger.info(f"Generating {len(inputs)} predictions...")
        
        import time
        latencies = []
        predictions = []
        
        # Batch generation with latency tracking
        # For accurate per-item latency, we need to generate one by one or trust the model adapter to return metadata
        # MVP: Generate loop to capture per-item latency
        for inp in tqdm(inputs, desc="Generating"):
            start = time.time()
            # We pass a list of 1 for now to reuse the batch interface
            batch_result = self.model.generate([inp]) 
            end = time.time()
            latencies.append((end - start) * 1000) # ms
            predictions.extend(batch_result)
        
        # Run evaluators
        metrics = {}
        for evaluator in self.evaluators:
            logger.info(f"Running evaluator: {evaluator.name}")
            eval_result = evaluator.evaluate(predictions, references, latencies=latencies)
            metrics[evaluator.name] = eval_result
            
        # Combine results
        detailed_results = []
        for i in range(len(inputs)):
            detailed_results.append({
                "input": inputs[i],
                "prediction": predictions[i],
                "reference": references[i]
            })
            
        return {
            "metrics": metrics,
            "details": detailed_results
        }
