import time
import statistics
from typing import List, Any, Dict
from .base import BaseEvaluator

class LatencyEvaluator(BaseEvaluator):
    """
    Measures latency prediction generation.
    Note: Real precision requires hooking into the Model.generate() start/end.
    Since we only see results post-hoc here, this implementation assumes
    metadata contains timing info or we are using a wrapper that captures it.
    
    For MVP: We will assume the Runner captures per-sample latency validation
    or this evaluator simply aggregates provided metadata.
    
    REVISION: To be useful without deeper hooks, we will create a 
    'ProfilingRunner' later. For now, this evaluator will look for
    'latency_ms' in the prediction metadata if available, or return placeholder.
    """
    
    def evaluate(self, predictions: List[str], references: List[Any], **kwargs) -> Dict[str, Any]:
        """
        Compute latency statistics.
        Expects 'metadata' in kwargs with 'latencies' list.
        """
        latencies = kwargs.get("latencies", [])
        
        if not latencies:
            return {"error": "No latency data captured"}
            
        return {
            "mean_latency_ms": statistics.mean(latencies),
            "p95_latency_ms": statistics.quantiles(latencies, n=20)[-1] if len(latencies) >= 20 else max(latencies),
            "min_latency_ms": min(latencies),
            "max_latency_ms": max(latencies)
        }
