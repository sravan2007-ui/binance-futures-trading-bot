class TradingBotError(Exception):
    """Base exception for all trading bot errors."""
    pass

class ValidationError(TradingBotError):
    """Raised when input parameters fail verification."""
    pass

class ConfigurationError(TradingBotError):
    """Raised when environment variables or .env file details are misconfigured."""
    pass

class APIError(TradingBotError):
    """Wrapper exception for Binance API specific errors."""
    def __init__(self, code: int, message: str, status_code: int = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(f"Binance API Error {code}: {message} (HTTP {status_code})")

class NetworkError(TradingBotError):
    """Wrapper exception for network timeouts and transport errors."""
    pass
