import json
import os
from typing import Dict, Any, List
from .base import BaseDataset
from ..core.config import TaskConfig

class JSONDataset(BaseDataset):
    """
    Dataset loader for JSON and JSONL files.
    """
    
    def __init__(self, config: TaskConfig):
        super().__init__(config)
        self.data: List[Dict[str, Any]] = []
        
    def load(self) -> None:
        """
        Load data from the specified path.
        """
        path = self.config.dataset_path
        if not path or not os.path.exists(path):
            raise FileNotFoundError(f"Dataset path not found: {path}")
            
        # Determine format
        if path.endswith('.jsonl'):
            with open(path, 'r') as f:
                raw_data = [json.loads(line) for line in f]
        else:
            with open(path, 'r') as f:
                raw_data = json.load(f)
                if not isinstance(raw_data, list):
                    raise ValueError("JSON dataset must be a list of objects.")
        
        # Apply strict mapping or assume standard keys
        # TODO: Add config for field mapping (e.g. "question" -> "prompt")
        self.data = raw_data
        
        # Optional: Subset for debugging
        if self.config.subset:
             self.data = self.data[:self.config.subset]

    def __len__(self) -> int:
        return len(self.data)
    
    def __getitem__(self, idx: int) -> Dict[str, Any]:
        item = self.data[idx]
        # Ensure minimal schema
        if "prompt" not in item and "input" in item:
            item["prompt"] = item["input"]
        if "reference" not in item and "target" in item:
            item["reference"] = item["target"]
            
        return item
