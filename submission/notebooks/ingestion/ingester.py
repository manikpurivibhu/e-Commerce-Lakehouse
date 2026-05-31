import logging
from typing import List, Dict, Any, Optional
import time
from .client import APIClient
from .validator import DataValidator
from .storage import DataStorage

logger = logging.getLogger(__name__)

class DataIngester:
    """Main ingestion orchestrator"""
    
    # Available endpoints from the API documentation
    endpoints = [
        'orders', 'order_items', 'customers', 'products', 
        'sellers', 'payments', 'reviews', 'geolocation'
    ]
    
    def __init__(self, api_base_url: str, username: str, password: str, 
                 output_dir: str = "output", quarantine_dir: str = "quarantine"):
        self.client = APIClient(api_base_url, username, password)
        self.validator = DataValidator(quarantine_dir)
        self.storage = DataStorage(output_dir)
        
    def _load_schemas(self) -> None:
        """Load schemas for all endpoints"""
        logger.info("Loading schemas for all endpoints...")
        
        for endpoint in self.endpoints:
            try:
                schema = self.client.get_schema(endpoint)
                self.validator.set_schema(endpoint, schema)
                logger.info(f"Loaded schema for {endpoint}: {schema.get('total_records', 0)} total records")
            except Exception as e:
                logger.warning(f"Could not load schema for {endpoint}: {e}")
    
    def _ingest_endpoint(self, endpoint: str, page_size: int = 1000) -> Dict[str, Any]:
        """Ingest all data from a single endpoint"""
        logger.info(f"Starting ingestion for endpoint: {endpoint}")
        
        stats = {
            'endpoint': endpoint,
            'pages_processed': 0,
            'total_records': 0,
            'new_records': 0,
            'invalid_records': 0,
            'errors': []
        }
        
        page = 1
        
        while True:
            try:
                logger.info(f"Fetching {endpoint} page {page}")
                
                # Fetch page data
                response = self.client.get(
                    f"/api/v1/data/{endpoint}",
                    params={"page": page, "page_size": page_size}
                )
                
                data = response.json()
                records = data.get('data', [])
                pagination = data.get('pagination', {})
                
                if not records:
                    logger.info(f"No more records for {endpoint}")
                    break
                
                # Validate records
                valid_records, invalid_records = self.validator.validate_batch(endpoint, records)
                
                # Save valid records
                new_count = self.storage.save_batch(endpoint, valid_records, page)
                
                # Update stats
                stats['pages_processed'] += 1
                stats['total_records'] += len(records)
                stats['new_records'] += new_count
                stats['invalid_records'] += len(invalid_records)
                
                logger.info(f"Page {page}: {len(records)} total, {new_count} new, {len(invalid_records)} invalid")
                
                # Check if we've reached the end
                if pagination.get('page') >= pagination.get('total_pages', 1):
                    logger.info(f"Reached end of {endpoint} data")
                    break
                
                page += 1
                
                # Small delay to be nice to the API
                time.sleep(0.1)
                
            except Exception as e:
                error_msg = f"Error processing {endpoint} page {page}: {e}"
                logger.error(error_msg)
                stats['errors'].append(error_msg)
                
                # Skip to next page on error, but don't fail completely
                page += 1
                
                # If we get too many consecutive errors, stop
                if len(stats['errors']) > 10:
                    logger.error(f"Too many errors for {endpoint}, stopping")
                    break
        
        logger.info(f"Completed {endpoint}: {stats['new_records']} new records from {stats['pages_processed']} pages")
        return stats
    
    def ingest_all(self, endpoints: Optional[List[str]] = None, page_size: int = 1000) -> Dict[str, Any]:
        """Ingest data from all specified endpoints"""
        if endpoints is None:
            endpoints = self.endpoints
        
        logger.info(f"Starting full ingestion for endpoints: {endpoints}")
        
        # Load schemas first
        self._load_schemas()
        
        overall_stats = {
            'start_time': time.time(),
            'endpoints': {},
            'total_new_records': 0,
            'total_invalid_records': 0
        }
        
        for endpoint in endpoints:
            try:
                endpoint_stats = self._ingest_endpoint(endpoint, page_size)
                overall_stats['endpoints'][endpoint] = endpoint_stats
                overall_stats['total_new_records'] += endpoint_stats['new_records']
                overall_stats['total_invalid_records'] += endpoint_stats['invalid_records']
                
            except Exception as e:
                logger.error(f"Failed to ingest {endpoint}: {e}")
                overall_stats['endpoints'][endpoint] = {'error': str(e)}
        
        overall_stats['end_time'] = time.time()
        overall_stats['duration_seconds'] = overall_stats['end_time'] - overall_stats['start_time']
        
        # Get storage stats
        storage_stats = self.storage.get_stats()
        overall_stats['storage_stats'] = storage_stats
        
        logger.info(f"Ingestion complete: {overall_stats['total_new_records']} new records in {overall_stats['duration_seconds']:.1f} seconds")
        
        return overall_stats