"""CLI entry point for DataGolf ETL pipeline."""
import argparse
import sys
from typing import Optional

from src.etl.orchestrator import ETLOrchestrator
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger("etl.main", settings.log_level)

def main():
    parser = argparse.ArgumentParser(description="DataGolf ETL Pipeline CLI")
    
    subparsers = parser.add_subparsers(dest="command", help="ETL command to run")
    
    # Core Load
    subparsers.add_parser("core", help="Sync players, courses, and schedules")
    
    # Rankings Load
    subparsers.add_parser("rankings", help="Sync current DG rankings")
    
    # Predictions Load
    preds_parser = subparsers.add_parser("preds", help="Sync predictions for an event")
    preds_parser.add_argument("--event-id", required=True, help="DataGolf Event ID")
    
    # Performance Backfill
    perf_parser = subparsers.add_parser("backfill-perf", help="Backfill historical performance data")
    perf_parser.add_argument("--tour", default="pga", help="Tour (pga, euro, etc.)")
    perf_parser.add_argument("--year", type=int, required=True, help="Calendar year to backfill")
    
    # DFS Backfill
    dfs_parser = subparsers.add_parser("backfill-dfs", help="Backfill historical DFS data")
    dfs_parser.add_argument("--tour", help="Optional tour filter")
    dfs_parser.add_argument("--year", type=int, help="Optional year filter")
    
    # Predictions Backfill
    preds_backfill_parser = subparsers.add_parser("backfill-preds", help="Backfill historical pre-tournament predictions")
    preds_backfill_parser.add_argument("--tour", default="pga", help="Tour (pga, euro, etc.)")
    preds_backfill_parser.add_argument("--year", type=int, required=True, help="Calendar year to backfill")
    
    # Odds Backfill
    odds_parser = subparsers.add_parser("backfill-odds", help="Backfill historical odds data")
    odds_parser.add_argument("--tour", help="Optional tour filter")
    odds_parser.add_argument("--year", type=int, help="Optional year filter")
    odds_parser.add_argument("--book", default="draftkings", help="Sportsbook (default: draftkings)")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
        
    orchestrator = ETLOrchestrator()
    
    try:
        if args.command == "core":
            orchestrator.run_core_load()
        elif args.command == "rankings":
            orchestrator.run_rankings_load()
        elif args.command == "preds":
            orchestrator.run_predictions_load(args.event_id)
        elif args.command == "backfill-perf":
            orchestrator.backfill_performance(args.tour, args.year)
        elif args.command == "backfill-dfs":
            orchestrator.backfill_dfs(args.tour, args.year)
        elif args.command == "backfill-preds":
            orchestrator.backfill_predictions(args.tour, args.year)
        elif args.command == "backfill-odds":
            orchestrator.backfill_odds(args.tour, args.year, args.book)
            
        logger.info(f"Command '{args.command}' completed successfully.")
        
    except Exception as e:
        logger.error(f"Error executing command '{args.command}': {e}")
        sys.exit(1)
    finally:
        orchestrator.close()

if __name__ == "__main__":
    main()
