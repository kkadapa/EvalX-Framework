import logging
from rich.logging import RichHandler
from rich.console import Console

def setup_logging(level: str = "INFO"):
    """
    Configure logging with Rich.
    """
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)]
    )
    
def get_logger(name: str):
    return logging.getLogger(name)

console = Console()
