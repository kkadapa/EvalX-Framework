from typing import List, Any, Dict
from .base import BaseEvaluator

class AccuracyEvaluator(BaseEvaluator):
    """
    Evaluates accuracy based on exact match or substring presence.
    """
    
    def evaluate(self, predictions: List[str], references: List[Any], **kwargs) -> Dict[str, Any]:
        """
        Compute accuracy metrics.
        """
        if not predictions or not references:
            return {"accuracy": 0.0, "count": 0}
            
        matches = 0
        total = len(predictions)
        
        mode = self.config.parameters.get("mode", "exact")
        ignore_case = self.config.parameters.get("ignore_case", True)
        
        for pred, ref in zip(predictions, references):
            p = str(pred).strip()
            r = str(ref).strip()
            
            if ignore_case:
                p = p.lower()
                r = r.lower()
                
            if mode == "exact":
                if p == r:
                    matches += 1
            elif mode == "contains":
                if r in p:
                    matches += 1
                    
        accuracy = matches / total if total > 0 else 0.0
        
        return {
            "accuracy": accuracy,
            "matches": matches,
            "total": total,
            "mode": mode
        }
