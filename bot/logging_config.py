import os
import re
import logging
from pathlib import Path

class RedactingFormatter(logging.Formatter):
    """
    Custom logging Formatter that redacts sensitive information such as 
    API keys, API secrets, and signatures from log outputs.
    """
    def __init__(self, fmt=None, datefmt=None, style='%'):
        super().__init__(fmt, datefmt, style)
        self.redact_patterns = []
        
        # Load API keys from environment to redact exact matches
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")
        
        if api_key and len(api_key) > 4:
            self.redact_patterns.append((re.escape(api_key), "[API_KEY_REDACTED]"))
        if api_secret and len(api_secret) > 4:
            self.redact_patterns.append((re.escape(api_secret), "[API_SECRET_REDACTED]"))
            
        # Regex to match signature parameters in query strings: e.g. signature=abc123xyz
        self.redact_patterns.append((r"signature=[a-fA-F0-9]+", "signature=[SIGNATURE_REDACTED]"))
        
        # Regex to match X-MBX-APIKEY header in dictionary or raw string representations
        self.redact_patterns.append((r"(?i)X-MBX-APIKEY['\"]?\s*:\s*['\"]?[^'\"]+['\"]?", "'X-MBX-APIKEY': '[API_KEY_REDACTED]'"))
        self.redact_patterns.append((r"(?i)x-mbx-apikey:\s*[^\s,]+", "x-mbx-apikey: [API_KEY_REDACTED]"))

    def format(self, record):
        # Format the log record first
        formatted = super().format(record)
        # Apply all redactions
        for pattern, replacement in self.redact_patterns:
            formatted = re.sub(pattern, replacement, formatted)
        return formatted

def setup_logging():
    """
    Sets up the logging configuration, routing logs to both the console 
    and a log file under the logs/ directory.
    """
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "trading_bot.log"
    
    # Root logger configuration
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Clear any existing handlers to prevent duplicate logging
    if logger.handlers:
        logger.handlers.clear()
        
    log_format = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # 1. File Handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_formatter = RedactingFormatter(log_format, datefmt=date_format)
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(logging.INFO)
    
    # 2. Console Handler (for simple standard output logging)
    console_handler = logging.StreamHandler()
    console_formatter = RedactingFormatter(log_format, datefmt=date_format)
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.WARNING) # Console shows warnings/errors, log file gets detailed info
    
    # Add handlers to the root logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # Return the file path for reference
    return str(log_file.resolve())
