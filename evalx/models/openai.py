import os
from typing import List, Dict, Any
from ..core.config import ModelConfig
from .base import BaseModel

try:
    from openai import OpenAI, OpenAIError
except ImportError:
    OpenAI = None

class OpenAIModel(BaseModel):
    """
    Adapter for OpenAI's Chat Completion API.
    Requires 'openai' package and OPENAI_API_KEY environment variable.
    """
    
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        if OpenAI is None:
            raise ImportError("The 'openai' package is required for OpenAIModel. Install it with `pip install openai`.")
            
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
             # Allow explicit key in parameters (less secure, but flexible)
            api_key = config.parameters.get("api_key")
            
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable or 'api_key' parameter is required.")
            
        self.client = OpenAI(api_key=api_key)
        self.model_name = config.model_name

    def generate(self, prompts: List[str], **kwargs) -> List[str]:
        """
        Generate responses using OpenAI Chat Completion.
        """
        responses = []
        
        # Merge config parameters with runtime kwargs
        params = {**self.config.parameters, **kwargs}
        
        # Remove internal params not for API
        params.pop("api_key", None)
        
        max_tokens = params.get("max_tokens", 100)
        temperature = params.get("temperature", 0.0)
        
        for prompt in prompts:
            try:
                # TODO: Implement batching or async for performance
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                content = response.choices[0].message.content
                responses.append(content)
            except Exception as e:
                responses.append(f"[ERROR] {str(e)}")
                
        return responses
