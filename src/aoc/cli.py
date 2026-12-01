# main.py
import argparse
from rich.console import Console
from aoc.client import AocClient

console = Console()

def main():
    parser = argparse.ArgumentParser(prog="aoc", description="Advent of Code Toolkit")
    subparsers = parser.add_subparsers(dest="command")

    # ---- collect (re-run on an existing day to refresh README, e.g. part 2) ----
    p_collect = subparsers.add_parser("collect")
    p_collect.add_argument("--day", "-d", type=int, required=True)
    p_collect.add_argument("--year", "-y", type=int, required=True)

    # ---- run ----
    p_run = subparsers.add_parser("run")
    p_run.add_argument("--day", "-d", type=int, required=True)
    p_run.add_argument("--year", "-y", type=int, required=True)
    p_run.add_argument("--part", "-p", type=int, required=True, choices=[1, 2])
    mode = p_run.add_mutually_exclusive_group()
    mode.add_argument("--test", "-t", action="store_true", help="Run on test_input.txt")
    mode.add_argument("--submit", "-s", action="store_true", help="Submit the real-input answer")

    args = parser.parse_args()
    if args.command is None:
        return parser.print_help()

    client = AocClient.load()

    console.rule("[bold blue]Advent of Code (AOC) Toolkit")
    if args.command == "collect":
        client.collect_day(args.year, args.day)

    elif args.command == "run":
        result = client.run_solution(args.year, args.day, args.part, args.test)
        if args.submit:
            client.submit(args.year, args.day, args.part, result)

if __name__ == "__main__":
    main()
