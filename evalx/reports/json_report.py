import json
import os
from typing import Dict, Any

class JSONReportGenerator:
    """
    Generates a JSON report from evaluation results.
    """
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        
    def generate(self, results: Dict[str, Any], filename: str):
        """
        Save results to JSON.
        """
        os.makedirs(self.output_dir, exist_ok=True)
        path = os.path.join(self.output_dir, filename)
        
        with open(path, 'w') as f:
            json.dump(results, f, indent=2)
            
        return path
