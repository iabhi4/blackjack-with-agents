import logging
from pathlib import Path
from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception_type,
    RetryCallState
)
from google.api_core.exceptions import ResourceExhausted

#Constants
MODEL_NAME = "gemini-2.0-flash"
TEMPERATURE = 0.4
LOG_DIR_NAME = 'logs'
LOG_FILE_NAME = 'app.log'


#Logging setup
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / LOG_DIR_NAME
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE_PATH = LOG_DIR / LOG_FILE_NAME
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE_PATH, encoding='utf-8')
    ]
)
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


#Retry logic
def _log_attempt_number(retry_state: RetryCallState):
    """
    Callback function used by tenacity to log warning messages 
    before sleeping due to a retry.
    """
    wait_time = retry_state.next_action.sleep
    msg = f"Rate Limit Hit. Retrying in {wait_time:.2f}s..."
    print(msg) 
    logging.warning(msg)

#decorator for llm calls
robust_llm_call = retry(
    reraise=True,
    stop=stop_after_attempt(6),
    wait=wait_random_exponential(multiplier=1, max=60),
    retry=retry_if_exception_type(ResourceExhausted),
    before_sleep=_log_attempt_number
)