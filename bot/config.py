import os
from dotenv import load_dotenv
from bot.exceptions import ConfigurationError

# Load environment variables from .env if present
load_dotenv()

class Config:
    """Manages environment credentials and execution state."""
    
    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY", "").strip()
        self.api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        
        # Flag indicating if we execute live on testnet or simulate locally
        live_env = os.getenv("BINANCE_LIVE_MODE", "True").strip().lower()
        self.live_mode = live_env in ("true", "1", "yes")

    def validate(self) -> None:
        """
        Validates the configuration.
        Raises ConfigurationError if API keys are missing in live testnet mode.
        """
        if self.live_mode:
            if not self.api_key or not self.api_secret:
                raise ConfigurationError(
                    "Binance API credentials missing. Please configure BINANCE_API_KEY "
                    "and BINANCE_API_SECRET in your .env file or environment. "
                    "Alternatively, set BINANCE_LIVE_MODE=False to run in mock mode."
                )
