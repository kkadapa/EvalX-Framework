from typing import List, Dict, Any
import json
import os
from datetime import datetime
from .config import EvalConfig
from .runner import Runner
from ..models.base import BaseModel
from ..datasets.base import BaseDataset
from ..evaluators.base import BaseEvaluator
from ..utils.logging import get_logger

logger = get_logger("evalx.pipeline")

class Pipeline:
    """
    Main entry point for running evaluations.
    Orchestrates multiple models, tasks, and evaluators.
    """
    
    def __init__(self, config: EvalConfig):
        self.config = config
        self._models: Dict[str, BaseModel] = {}
        self._datasets: Dict[str, BaseDataset] = {}
        self._evaluators: Dict[str, BaseEvaluator] = {}
        
    def register_model(self, name: str, model: BaseModel):
        self._models[name] = model
        
    def register_dataset(self, name: str, dataset: BaseDataset):
        self._datasets[name] = dataset
        
    def register_evaluator(self, name: str, evaluator: BaseEvaluator):
        self._evaluators[name] = evaluator

    def run(self):
        """
        Execute the pipeline based on configuration.
        """
        logger.info(f"Initializing pipeline run: {self.config.run_name}")
        
        results = {}
        
        # Iterate through combinations
        for model_cfg in self.config.models:
            model = self._models.get(model_cfg.model_name)
            if not model:
                logger.error(f"Model {model_cfg.model_name} not registered.")
                continue
                
            for task_cfg in self.config.tasks:
                dataset = self._datasets.get(task_cfg.name)
                if dataset is None:
                    logger.error(f"Dataset {task_cfg.name} not registered.")
                    continue
                
                # Instantiate requested evaluators
                active_evaluators = []
                for eval_cfg in self.config.evaluators:
                    evaluator = self._evaluators.get(eval_cfg.name)
                    if evaluator:
                        active_evaluators.append(evaluator)
                    else:
                         logger.warning(f"Evaluator {eval_cfg.name} not registered.")
                
                logger.info(f"Running {model.name} on {task_cfg.name}")
                runner = Runner(model, dataset, active_evaluators)
                run_metrics = runner.run()
                
                key = f"{model.name}_{task_cfg.name}"
                results[key] = run_metrics
                
        self._save_results(results)
        return results

    def _save_results(self, results: Dict[str, Any]):
        os.makedirs(self.config.output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.config.output_dir}/{self.config.run_name}_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved to {filename}")
