import logging
from binance.client import Client as BinanceClient
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.exceptions import APIError, NetworkError

logger = logging.getLogger(__name__)

class BinanceFuturesClient:
    """
    Client wrapper for python-binance targeting the Binance Futures (USDT-M) Testnet.
    Provides standardized exception handling, error translations, and ping verification.
    """
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        try:
            # Initialize official python-binance client targeting Futures Testnet
            self.client = BinanceClient(
                api_key=self.api_key, 
                api_secret=self.api_secret, 
                testnet=True
            )
            logger.info("Successfully initialized python-binance Client in Testnet mode.")
        except Exception as e:
            logger.exception("Failed to initialize python-binance client connection.")
            raise NetworkError(f"API Client initialization failed: {str(e)}")

    def ping(self) -> bool:
        """
        Pings the Binance Futures server to verify credentials and connectivity.
        Returns True if successful, False otherwise.
        """
        try:
            self.client.futures_ping()
            logger.info("Binance Futures Testnet ping check passed.")
            return True
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"Ping failed: {str(e)}")
            return False

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None
    ) -> dict:
        """
        Places a LIMIT or MARKET futures order on the Testnet.
        
        Args:
            symbol (str): Trading pair (e.g. BTCUSDT)
            side (str): BUY or SELL
            order_type (str): MARKET or LIMIT
            quantity (float): Order size
            price (float, optional): Limit price. Required for LIMIT orders.
            
        Returns:
            dict: Raw API response from Binance Futures.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        # Limit orders require price and timeInForce parameters
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC" # Good 'Til Cancelled
            
        logger.info(f"Submitting order to Binance: {params}")
        
        try:
            # Place order on USDT-M futures endpoints
            response = self.client.futures_create_order(**params)
            logger.info(f"Binance order response: {response}")
            return response
        except BinanceAPIException as e:
            logger.error(f"Binance API error: code={e.code}, message={e.message}")
            raise APIError(code=e.code, message=e.message, status_code=e.status_code)
        except BinanceRequestException as e:
            logger.error(f"Binance Network/Request error: {str(e)}")
            raise NetworkError(f"Binance API network failure: {str(e)}")
        except Exception as e:
            logger.exception(f"Unexpected error calling Binance API: {str(e)}")
            raise NetworkError(f"Unexpected API integration failure: {str(e)}")
