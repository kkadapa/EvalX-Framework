from abc import ABC, abstractmethod
from typing import List, Dict, Any, Union
from ..core.config import EvaluatorConfig

class BaseEvaluator(ABC):
    """
    Abstract base class for all Evaluators in EvalX.
    """
    
    def __init__(self, config: EvaluatorConfig):
        self.config = config

    @abstractmethod
    def evaluate(self, predictions: List[str], references: List[Any], **kwargs) -> Dict[str, Any]:
        """
        Compute metrics for a batch of predictions against references.
        
        Args:
            predictions: List of model outputs.
            references: List of gold standard answers/references.
            **kwargs: Additional context if needed.
            
        Returns:
            Dictionary containing metrics (e.g., {"accuracy": 0.85}).
        """
        pass
    
    @property
    def name(self) -> str:
        return self.config.name
