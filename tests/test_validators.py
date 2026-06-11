import unittest
import os
import sys

# Adjust python path to import bot modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from bot.validators import validate_all, ValidationError

class TestValidators(unittest.TestCase):
    """Unit tests for the validator functions in validators.py."""

    def test_valid_market_order(self):
        """Verifies that a valid market order parses correctly and excludes price."""
        res = validate_all("btcusdt", "buy", "market", 0.005)
        self.assertEqual(res["symbol"], "BTCUSDT")
        self.assertEqual(res["side"], "BUY")
        self.assertEqual(res["type"], "MARKET")
        self.assertEqual(res["quantity"], 0.005)
        self.assertNotIn("price", res)

    def test_valid_limit_order(self):
        """Verifies that a valid limit order parses correctly and includes price."""
        res = validate_all("ETHUSDT", "SELL", "LIMIT", 1.5, price=2800.5)
        self.assertEqual(res["symbol"], "ETHUSDT")
        self.assertEqual(res["side"], "SELL")
        self.assertEqual(res["type"], "LIMIT")
        self.assertEqual(res["quantity"], 1.5)
        self.assertEqual(res["price"], 2800.5)

    def test_invalid_symbol(self):
        """Verifies symbol validation checks for format and characters."""
        with self.assertRaises(ValidationError):
            validate_all("BTC-USDT", "BUY", "MARKET", 0.1)
        with self.assertRaises(ValidationError):
            validate_all("", "BUY", "MARKET", 0.1)

    def test_invalid_side(self):
        """Verifies order side validation checks for BUY or SELL."""
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "HOLD", "MARKET", 0.1)
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "buyy", "MARKET", 0.1)

    def test_invalid_type(self):
        """Verifies order type validation checks for MARKET or LIMIT."""
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "STOP_LIMIT", 0.1)

    def test_invalid_quantity(self):
        """Verifies quantity checks are float, non-negative, and greater than 0."""
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "MARKET", -0.01)
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "MARKET", 0.0)
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "MARKET", "abc")

    def test_limit_order_missing_price(self):
        """Verifies that LIMIT orders fail when price is missing or invalid."""
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "LIMIT", 0.1, price=None)
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "LIMIT", 0.1, price=-10.0)
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "LIMIT", 0.1, price="abc")

    def test_market_order_with_price(self):
        """Verifies that MARKET orders explicitly reject a price parameter."""
        with self.assertRaises(ValidationError):
            validate_all("BTCUSDT", "BUY", "MARKET", 0.1, price=100.0)

if __name__ == "__main__":
    unittest.main()
