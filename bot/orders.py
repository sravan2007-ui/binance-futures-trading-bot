import logging
import random
import time
from bot.config import Config
from bot.client import BinanceFuturesClient
from bot.validators import validate_all
from bot.exceptions import ValidationError, ConfigurationError, APIError, NetworkError

logger = logging.getLogger(__name__)

def execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    config: Config = None
) -> dict:
    """
    Validates parameter inputs and executes the order.
    
    If config.live_mode is False, performs a mock execution locally,
    returning a dictionary with standard Binance responses.
    
    Args:
        symbol (str): e.g. BTCUSDT
        side (str): BUY or SELL
        order_type (str): MARKET or LIMIT
        quantity (float): Order quantity
        price (float, optional): Limit price
        config (Config, optional): Config instance.
        
    Returns:
        dict: A structured execution result with success flag and data/error messages.
    """
    if config is None:
        config = Config()

    logger.info(
        f"Processing order request: symbol={symbol}, side={side}, type={order_type}, "
        f"quantity={quantity}, price={price}, live_mode={config.live_mode}"
    )

    # 1. Parameter validation
    try:
        validated = validate_all(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )
        logger.info(f"Input validation succeeded: {validated}")
    except ValidationError as e:
        logger.error(f"Validation failed: {str(e)}")
        return {
            "success": False,
            "error_type": "ValidationError",
            "message": str(e),
            "data": None
        }

    # 2. Config validation (for live orders)
    try:
        config.validate()
    except ConfigurationError as e:
        logger.error(f"Configuration validation failed: {str(e)}")
        return {
            "success": False,
            "error_type": "ConfigurationError",
            "message": str(e),
            "data": None
        }

    # 3. Dry-Run / Mock execution
    if not config.live_mode:
        logger.info("Executing order in DRY-RUN mode. Mocking REST response.")
        
        # Simulate network latency
        time.sleep(0.15)
        
        mock_price = validated.get("price") or 95600.5
        
        mock_data = {
            "orderId": random.randint(1000000000, 9999999999),
            "symbol": validated["symbol"],
            "status": "FILLED" if validated["type"] == "MARKET" else "NEW",
            "clientOrderId": f"mock_cli_{int(time.time() * 1000)}",
            "price": f"{mock_price:.4f}" if "price" in validated else "0.0000",
            "origQty": f"{validated['quantity']:.4f}",
            "executedQty": f"{validated['quantity']:.4f}" if validated["type"] == "MARKET" else "0.0000",
            "cumQty": f"{validated['quantity']:.4f}" if validated["type"] == "MARKET" else "0.0000",
            "avgPrice": f"{mock_price:.4f}" if validated["type"] == "MARKET" else "0.0000",
            "side": validated["side"],
            "type": validated["type"],
            "timeInForce": "GTC" if validated["type"] == "LIMIT" else "",
            "updateTime": int(time.time() * 1000)
        }
        
        logger.info(f"Mock order generated: {mock_data}")
        return {
            "success": True,
            "error_type": None,
            "message": "Order simulated successfully (DRY-RUN mode)",
            "data": mock_data
        }

    # 4. Live API Placement
    try:
        client = BinanceFuturesClient(
            api_key=config.api_key, 
            api_secret=config.api_secret
        )
        
        response_data = client.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["type"],
            quantity=validated["quantity"],
            price=validated.get("price")
        )
        
        logger.info(f"Live order placed successfully. Response: {response_data}")
        return {
            "success": True,
            "error_type": None,
            "message": "Order successfully executed on Binance Futures Testnet.",
            "data": response_data
        }
    except APIError as e:
        logger.error(f"Binance API failure: {str(e)}")
        return {
            "success": False,
            "error_type": "APIError",
            "message": f"Binance API Error {e.code}: {e.message}",
            "data": None
        }
    except NetworkError as e:
        logger.error(f"Binance Connection/Network failure: {str(e)}")
        return {
            "success": False,
            "error_type": "NetworkError",
            "message": f"Network transport error: {str(e)}",
            "data": None
        }
    except Exception as e:
        logger.exception(f"Unexpected order execution error: {str(e)}")
        return {
            "success": False,
            "error_type": "SystemError",
            "message": f"An unexpected system error occurred: {str(e)}",
            "data": None
        }
