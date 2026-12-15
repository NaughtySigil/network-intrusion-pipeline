import logging 
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent

log_directory = project_root / "logs"

log_directory.mkdir(parents=True, exist_ok=True)

log_file = log_directory /"pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("network_pipeline")

if __name__== "__main__":

    logger.info("Logging system initialized.")
    
    logger.warning("This is a test warning.")
    
    logger.error("This is a test error.")
    
    
    