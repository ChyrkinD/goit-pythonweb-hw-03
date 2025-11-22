import logging

logging.basicConfig(
    level=logging.INFO,  # Set the minimum logging level to INFO
    format="%(asctime)s - %(levelname)s - %(message)s",  # Define log message format
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)
