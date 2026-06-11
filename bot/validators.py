import re
from bot.exceptions import ValidationError

def validate_symbol(symbol: str) -> str:
    """Validates and normalizes the trading pair symbol (e.g. BTCUSDT)."""
    if not symbol:
        raise ValidationError("Symbol is required (e.g., BTCUSDT).")
    cleaned = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{3,20}$", cleaned):
        raise ValidationError(
            f"Invalid symbol format: '{symbol}'. Must be alphanumeric and 3-20 characters long."
        )
    return cleaned

def validate_side(side: str) -> str:
    """Validates and normalizes order side to BUY or SELL."""
    if not side:
        raise ValidationError("Side is required (BUY or SELL).")
    cleaned = side.strip().upper()
    if cleaned not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side: '{side}'. Side must be either BUY or SELL.")
    return cleaned

def validate_order_type(order_type: str) -> str:
    """Validates and normalizes order type to MARKET or LIMIT."""
    if not order_type:
        raise ValidationError("Order type is required (MARKET or LIMIT).")
    cleaned = order_type.strip().upper()
    valid_types = ("MARKET", "LIMIT")
    if cleaned not in valid_types:
        raise ValidationError(
            f"Invalid order type: '{order_type}'. Must be either MARKET or LIMIT."
        )
    return cleaned

def validate_quantity(quantity) -> float:
    """Validates that quantity is a valid float greater than 0."""
    if quantity is None:
        raise ValidationError("Quantity is required.")
    try:
        val = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid quantity: '{quantity}'. Must be a valid number.")
    if val <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {val}.")
    return val

def validate_price(price, order_type: str) -> float:
    """
    Validates order price according to type.
    - LIMIT orders must require price > 0.
    - MARKET orders must reject price (raise ValidationError).
    """
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            val = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid price: '{price}'. Must be a valid number.")
        if val <= 0:
            raise ValidationError(f"Price must be greater than 0 for LIMIT orders. Got: {val}.")
        return val
    elif order_type == "MARKET":
        if price is not None:
            raise ValidationError("MARKET orders must not specify a price.")
        return None
    return None

def validate_all(symbol: str, side: str, order_type: str, quantity, price=None) -> dict:
    """
    Validates all order inputs together and returns a cleaned dictionary of arguments.
    Raises ValidationError if any check fails.
    """
    cleaned_symbol = validate_symbol(symbol)
    cleaned_side = validate_side(side)
    cleaned_type = validate_order_type(order_type)
    cleaned_qty = validate_quantity(quantity)
    cleaned_price = validate_price(price, cleaned_type)
    
    result = {
        "symbol": cleaned_symbol,
        "side": cleaned_side,
        "type": cleaned_type,
        "quantity": cleaned_qty
    }
    if cleaned_price is not None:
        result["price"] = cleaned_price
        
    return result
