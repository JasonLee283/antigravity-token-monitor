"""
Main Entry Point for Antigravity Token Monitor
Compatible with Antigravity Sidecar lifecycle & standalone execution.
"""

import sys
import os
import time
import argparse
import signal

# Add current directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from token_engine import TokenEngine, TokenStats
from floating_widget import FloatingTokenWidget, format_number


def run_cli_once(engine: TokenEngine):
    stats = engine.parse_token_stats()
    if not stats:
        print("No active Antigravity conversations found.")
        return 1

    pct = stats.usage_percentage
    print("\n" + "=" * 55)
    print("        ANTIGRAVITY CONTEXT & TOKEN USAGE        ")
    print("=" * 55)
    print(f"  Conversation ID : {stats.conversation_id}")
    print(f"  Active Model    : {stats.model_name}")
    print(f"  Recorded Turns  : {stats.turn_count}")
    print("-" * 55)
    print(f"  Cached Prompt   : {stats.cached_prompt_tokens:>10,} tokens  ({format_number(stats.cached_prompt_tokens)})")
    print(f"  New Prompt Input: {stats.incremental_prompt_tokens:>10,} tokens  ({format_number(stats.incremental_prompt_tokens)})")
    print(f"  Thought / Output: {stats.output_tokens:>10,} tokens  ({format_number(stats.output_tokens)})")
    print("-" * 55)
    print(f"  Total Context   : {stats.total_prompt_tokens:>10,} / {stats.context_limit:,} tokens")
    print(f"  Context Usage   : {pct:>9.2f}%")
    print("=" * 55 + "\n")
    return 0


def run_cli_watch(engine: TokenEngine, interval: float = 2.0):
    print("Watching Antigravity conversations in real-time... (Press Ctrl+C to exit)\n")
    last_turn = -1
    try:
        while True:
            stats = engine.parse_token_stats()
            if stats:
                if stats.turn_count != last_turn:
                    last_turn = stats.turn_count
                    pct = stats.usage_percentage
                    color_tag = "OK" if pct < 50 else ("WARN" if pct < 80 else "ALERT")
                    print(
                        f"[{time.strftime('%H:%M:%S')}] [{color_tag}] "
                        f"Context: {format_number(stats.total_prompt_tokens)}/{format_number(stats.context_limit)} ({pct:.1f}%) | "
                        f"Cached: {format_number(stats.cached_prompt_tokens)} | "
                        f"New: {format_number(stats.incremental_prompt_tokens)} | "
                        f"Out: {format_number(stats.output_tokens)} | "
                        f"Turn #{stats.turn_count}"
                    )
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nMonitor stopped.")


def run_gui(refresh_ms: int = 1500, alpha: float = 0.92):
    engine = TokenEngine()
    app = FloatingTokenWidget(
        engine=engine,
        refresh_interval_ms=refresh_ms,
        always_on_top=True,
        initial_alpha=alpha,
    )

    # Handle graceful exit on Windows/Unix
    def signal_handler(signum, frame):
        try:
            app.root.destroy()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    app.run()


def main():
    parser = argparse.ArgumentParser(description="Antigravity Context & Token Usage Monitor")
    parser.add_argument("--cli", action="store_true", help="Print current token stats once in terminal and exit")
    parser.add_argument("--watch", action="store_true", help="Watch token usage in terminal stream")
    parser.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds (CLI watch mode)")
    parser.add_argument("--alpha", type=float, default=0.92, help="Window opacity (0.3 to 1.0)")
    parser.add_argument("--refresh-ms", type=int, default=1500, help="GUI refresh interval in milliseconds")

    args = parser.parse_args()

    engine = TokenEngine()

    if args.cli:
        sys.exit(run_cli_once(engine))
    elif args.watch:
        run_cli_watch(engine, interval=args.interval)
    else:
        run_gui(refresh_ms=args.refresh_ms, alpha=args.alpha)


if __name__ == "__main__":
    main()
