import os
from typing import List, Dict, Any
from ..core.config import ModelConfig
from .base import BaseModel

try:
    from groq import Groq
except ImportError:
    Groq = None

class GroqModel(BaseModel):
    """
    Adapter for Groq's high-speed inference API.
    Requires 'groq' package and GROQ_API_KEY environment variable.
    """
    
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        if Groq is None:
            raise ImportError("The 'groq' package is required for GroqModel. Install it with `pip install groq`.")
            
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
             # Allow explicit key in parameters
            api_key = config.parameters.get("api_key")
            
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable or 'api_key' parameter is required.")
            
        self.client = Groq(api_key=api_key)
        self.model_name = config.model_name

    def generate(self, prompts: List[str], **kwargs) -> List[str]:
        """
        Generate responses using Groq API.
        """
        responses = []
        
        # Merge config parameters with runtime kwargs
        params = {**self.config.parameters, **kwargs}
        params.pop("api_key", None)
        
        max_tokens = params.get("max_tokens", 100)
        temperature = params.get("temperature", 0.7)
        
        for prompt in prompts:
            try:
                chat_completion = self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    model=self.model_name,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                content = chat_completion.choices[0].message.content
                responses.append(content)
            except Exception as e:
                responses.append(f"[ERROR] {str(e)}")
                
        return responses
