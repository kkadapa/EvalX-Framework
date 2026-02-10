from abc import ABC, abstractmethod
from typing import List, Union, Dict, Any
from ..core.config import ModelConfig

class BaseModel(ABC):
    """
    Abstract base class for all Model Adapters in EvalX.
    
    Implement this class to wrap different model providers (e.g., OpenAI, HuggingFace, internal APIs).
    """
    
    def __init__(self, config: ModelConfig):
        self.config = config

    @abstractmethod
    def generate(self, prompts: List[str], **kwargs) -> List[str]:
        """
        Generate responses for a batch of prompts.
        
        Args:
            prompts: List of input strings.
            **kwargs: Override default generation parameters.
            
        Returns:
            List of generated strings corresponding to the inputs.
        """
        pass
    
    @property
    def name(self) -> str:
        return self.config.model_name
