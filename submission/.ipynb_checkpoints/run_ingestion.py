#!/usr/bin/env python3
"""
Data Ingestion Script for Blue Owls Mock API

This script demonstrates the complete ingestion pipeline with:
- Authentication and automatic token refresh
- Retry logic with exponential backoff
- Response validation and quarantine of malformed records
- Paginated extraction across all endpoints
- Idempotent operation (no duplicates on re-runs)
"""

import os
import logging
import json
from pathlib import Path
from ingestion.ingester import DataIngester

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        
        logging.StreamHandler(),
        logging.FileHandler('ingestion.log')
    ]
)

logger = logging.getLogger(__name__)

def main():
    # Configuration from environment variables
    API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')
    API_USERNAME = os.getenv('API_USERNAME', 'candidate')
    API_PASSWORD = os.getenv('API_PASSWORD', 'blue-owls-2026')
    
    # Output directories
    OUTPUT_DIR = 'output'
    QUARANTINE_DIR = 'quarantine'
    
    logger.info("Starting data ingestion process")
    logger.info(f"API Base URL: {API_BASE_URL}")
    logger.info(f"Output Directory: {OUTPUT_DIR}")
    
    try:
        # Initialize ingester
        ingester = DataIngester(
            api_base_url=API_BASE_URL,
            username=API_USERNAME,
            password=API_PASSWORD,
            output_dir=OUTPUT_DIR,
            quarantine_dir=QUARANTINE_DIR
        )
        
        # Run full ingestion
        stats = ingester.ingest_all(page_size=1000)
        
        # Save stats
        stats_file = Path(OUTPUT_DIR) / 'ingestion_stats.json'
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        # Print summary
        print("\n" + "="*60)
        print("INGESTION SUMMARY")
        print("="*60)
        print(f"Duration: {stats['duration_seconds']:.1f} seconds")
        print(f"Total new records: {stats['total_new_records']:,}")
        print(f"Total invalid records: {stats['total_invalid_records']:,}")
        print()
        
        for endpoint, endpoint_stats in stats['endpoints'].items():
            if 'error' in endpoint_stats:
                print(f"{endpoint}: ERROR - {endpoint_stats['error']}")
            else:
                print(f"{endpoint}: {endpoint_stats['new_records']:,} new records "
                      f"({endpoint_stats['pages_processed']} pages)")
        
        print(f"\nStats saved to: {stats_file}")
        print(f"Data saved to: {OUTPUT_DIR}/")
        
        if stats['total_invalid_records'] > 0:
            print(f"Invalid records quarantined to: {QUARANTINE_DIR}/")
        
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise

if __name__ == "__main__":
    main()