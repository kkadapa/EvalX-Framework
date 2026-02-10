from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, ConfigDict

class ModelConfig(BaseModel):
    """Configuration for loading a model."""
    model_name: str = Field(..., description="Name or path of the model")
    model_type: str = Field("custom", description="Type of model adapter to use (e.g., 'openai', 'huggingface', 'custom')")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Model-specific parameters (e.g., temperature, max_tokens)")
    
    model_config = ConfigDict(extra="forbid")

class EvaluatorConfig(BaseModel):
    """Configuration for an evaluator."""
    name: str = Field(..., description="Name of the evaluator")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Evaluator-specific parameters")

class TaskConfig(BaseModel):
    """Configuration for a specific evaluation task."""
    name: str = Field(..., description="Name of the task/dataset")
    dataset_path: Optional[str] = Field(None, description="Path to local dataset if applicable")
    dataset_name: Optional[str] = Field(None, description="Name of the dataset in a registry/hub")
    split: str = Field("test", description="Dataset split to use")
    subset: Optional[int] = Field(None, description="Number of samples to run (for debugging)")

class EvalConfig(BaseModel):
    """Global configuration for an evaluation run."""
    run_name: str = Field(..., description="Unique name for this run")
    models: List[ModelConfig] = Field(..., description="List of models to evaluate")
    tasks: List[TaskConfig] = Field(..., description="List of tasks to evaluate on")
    evaluators: List[EvaluatorConfig] = Field(..., description="List of evaluators to apply")
    seed: int = Field(42, description="Random seed for reproducibility")
    output_dir: str = Field("output", description="Directory to save results")
    max_concurrency: int = Field(1, description="Maximum number of concurrent evaluations")
