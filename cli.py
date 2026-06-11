import os
import sys
import argparse
import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

# Import bot package modules
from bot import setup_logging, execute_order, Config

console = Console()

def print_welcome() -> None:
    """Prints a beautiful CLI application header."""
    welcome_text = (
        "[bold cyan]⚡ Binance Futures Trading Bot ⚡[/bold cyan]\n"
        "[dim]USDT-M Futures Testnet CLI Order Placer[/dim]"
    )
    console.print(Panel(welcome_text, border_style="cyan", expand=False))

def display_result(result: dict) -> None:
    """Renders a gorgeous panel summarizing the execution of the order."""
    if result["success"]:
        data = result["data"]
        res_table = Table(show_header=False, box=None)
        
        res_table.add_row("Order ID:", f"[bold green]{data.get('orderId')}[/bold green]")
        res_table.add_row("Status:", f"[cyan]{data.get('status')}[/cyan]")
        res_table.add_row("Symbol:", f"[yellow]{data.get('symbol')}[/yellow]")
        res_table.add_row(
            "Side:", 
            f"[bold green]{data.get('side')}[/bold green]" if data.get("side") == "BUY" else f"[bold red]{data.get('side')}[/bold red]"
        )
        res_table.add_row("Type:", f"[blue]{data.get('type')}[/blue]")
        res_table.add_row("Executed Qty / Orig:", f"{data.get('executedQty')} / {data.get('origQty')}")
        
        # Determine filling price
        avg_price = data.get("avgPrice")
        price = data.get("price")
        if avg_price and float(avg_price) > 0:
            res_table.add_row("Avg Fill Price:", f"[yellow]{avg_price} USDT[/yellow]")
        elif price and float(price) > 0:
            res_table.add_row("Limit Price:", f"[yellow]{price} USDT[/yellow]")
            
        update_time = data.get("updateTime")
        if update_time:
            dt = datetime.datetime.fromtimestamp(update_time / 1000)
            res_table.add_row("Update Time:", dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])
            
        if data.get("clientOrderId"):
            res_table.add_row("Client Order ID:", f"{data.get('clientOrderId')}")

        console.print("\n")
        console.print(Panel(
            res_table,
            title="[bold green]✔ Order Placed Successfully[/bold green]",
            border_style="green",
            subtitle=result["message"]
        ))
    else:
        err_table = Table(show_header=False, box=None)
        err_table.add_row("Error Category:", f"[bold red]{result['error_type']}[/bold red]")
        err_table.add_row("Error Details:", f"[red]{result['message']}[/red]")
        
        console.print("\n")
        console.print(Panel(
            err_table,
            title="[bold red]❌ Order Failed[/bold red]",
            border_style="red"
        ))

def run_interactive(config: Config) -> None:
    """Executes the interactive prompt sequence when no command-line arguments are passed."""
    print_welcome()
    
    # 1. Ask for execution mode
    if not config.api_key or not config.api_secret:
        console.print("[yellow]⚠ Binance API credentials not found in environment or .env file.[/yellow]")
        console.print("[yellow]Forcing DRY-RUN (Mock) mode execution.[/yellow]")
        config.live_mode = False
    else:
        config.live_mode = Confirm.ask("Execute order live on Binance Futures Testnet?", default=config.live_mode)
        
    # 2. Get inputs
    symbol = Prompt.ask("Enter Symbol", default="BTCUSDT").upper().strip()
    side = Prompt.ask("Select Side", choices=["BUY", "SELL"], default="BUY")
    order_type = Prompt.ask("Select Order Type", choices=["MARKET", "LIMIT"], default="MARKET")
    
    # Prompt for quantity
    quantity_str = Prompt.ask("Enter Quantity (e.g. 0.001)")
    try:
        quantity = float(quantity_str)
    except ValueError:
        quantity = quantity_str
        
    # Limit price (only for LIMIT)
    price = None
    if order_type == "LIMIT":
        price_str = Prompt.ask("Enter Limit Price (required for LIMIT)")
        try:
            price = float(price_str)
        except ValueError:
            price = price_str

    # Print summary
    console.print("\n[bold]Order Request Summary[/bold]")
    summary_table = Table(show_header=False, box=None)
    summary_table.add_row("Symbol:", f"[yellow]{symbol}[/yellow]")
    summary_table.add_row("Side:", f"[bold green]{side}[/bold green]" if side == "BUY" else f"[bold red]{side}[/bold red]")
    summary_table.add_row("Type:", f"[blue]{order_type}[/blue]")
    summary_table.add_row("Quantity:", f"{quantity}")
    if price is not None:
        summary_table.add_row("Price:", f"{price} USDT")
        
    mode_text = "[bold red]LIVE TESTNET[/bold red]" if config.live_mode else "[bold yellow]DRY-RUN (MOCK)[/bold yellow]"
    summary_table.add_row("Execution Mode:", mode_text)
    
    console.print(Panel(summary_table, border_style="blue", expand=False))
    
    confirm = Confirm.ask("Do you want to submit this order?", default=True)
    if not confirm:
        console.print("[yellow]Order submission canceled.[/yellow]")
        return
        
    with console.status("[bold green]Sending order to Binance Futures Testnet...[/bold green]"):
        result = execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            config=config
        )
        
    display_result(result)

def main() -> None:
    # Set up file logging
    setup_logging()
    
    # Init config
    config = Config()
    
    parser = argparse.ArgumentParser(
        description="Binance Futures (USDT-M) Testnet Trading Bot",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("--symbol", type=str, help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL"], help="Order side (BUY/SELL)")
    parser.add_argument("--type", type=str, choices=["MARKET", "LIMIT"], help="Order type (MARKET/LIMIT)")
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit price (required for LIMIT, must be omitted for MARKET)")
    parser.add_argument("--dry-run", action="store_true", help="Run locally with mocked API response")
    parser.add_argument("--interactive", "-i", action="store_true", help="Launch interactive prompts wizard")
    
    args = parser.parse_args()
    
    # Check if CLI parameters are provided
    has_arguments = any([args.symbol, args.side, args.type, args.quantity, args.price])
    
    # Respect the dry-run flag
    if args.dry_run:
        config.live_mode = False
        
    if args.interactive or not has_arguments:
        try:
            run_interactive(config)
        except KeyboardInterrupt:
            console.print("\n[yellow]\nSession aborted. Goodbye![/yellow]")
            sys.exit(0)
    else:
        # Direct CLI argument execution
        # Check required fields
        missing = []
        if not args.symbol: missing.append("--symbol")
        if not args.side: missing.append("--side")
        if not args.type: missing.append("--type")
        if args.quantity is None: missing.append("--quantity")
        
        if missing:
            parser.error(f"Missing parameters: {', '.join(missing)}. Use -i for interactive mode.")
            
        result = execute_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            config=config
        )
        display_result(result)
        
        if not result["success"]:
            sys.exit(1)

if __name__ == "__main__":
    main()
