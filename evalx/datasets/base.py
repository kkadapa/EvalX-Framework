from abc import ABC, abstractmethod
from typing import List, Dict, Any, Iterator
from ..core.config import TaskConfig

class BaseDataset(ABC):
    """
    Abstract base class for all Datasets in EvalX.
    """
    
    def __init__(self, config: TaskConfig):
        self.config = config

    @abstractmethod
    def load(self) -> None:
        """
        Load the data from source (disk, API, etc.).
        """
        pass

    @abstractmethod
    def __len__(self) -> int:
        """Return the number of examples."""
        pass
    
    @abstractmethod
    def __getitem__(self, idx: int) -> Dict[str, Any]:
        """
        Return a single example.
        Expected keys: 'prompt', 'reference', 'metadata' (optional).
        """
        pass

    def __iter__(self) -> Iterator[Dict[str, Any]]:
        for i in range(len(self)):
            yield self[i]
