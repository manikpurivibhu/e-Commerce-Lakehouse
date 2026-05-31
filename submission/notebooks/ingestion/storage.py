import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Set
import hashlib

logger = logging.getLogger(__name__)

class DataStorage:
    """Handles idempotent data storage with deduplication"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.processed_hashes = {}
        
    def _load_existing_hashes(self, endpoint: str) -> Set[str]:
        """Load hashes of existing records to prevent duplicates"""
        hash_file = self.output_dir / "ingestion" / endpoint / f"{endpoint}_hashes.json"
        hash_file.parent.mkdir(parents=True, exist_ok=True)
        if hash_file.exists():
            try:
                with open(hash_file, 'r') as f:
                    return set(json.load(f))
            except Exception as e:
                logger.warning(f"Could not load existing hashes for {endpoint}: {e}")
        return set()
    
    def _save_hashes(self, endpoint: str, hashes: Set[str]) -> None:
        """Save record hashes for deduplication"""
        hash_file = self.output_dir / "ingestion" / endpoint / f"{endpoint}_hashes.json"
        try:
            with open(hash_file, 'w') as f:
                json.dump(list(hashes), f)
        except Exception as e:
            logger.error(f"Could not save hashes for {endpoint}: {e}")
    
    def _get_record_hash(self, record: Dict[str, Any]) -> str:
        """Generate hash for a record to detect duplicates"""
        # Sort keys to ensure consistent hashing
        record_str = json.dumps(record, sort_keys=True)
        return hashlib.md5(record_str.encode()).hexdigest()
    
    def save_batch(self, endpoint: str, records: List[Dict[str, Any]], page: int) -> int:
        """Save a batch of records, returning count of new records saved"""
        if not records:
            return 0
            
        # Load existing hashes for deduplication
        if endpoint not in self.processed_hashes:
            self.processed_hashes[endpoint] = self._load_existing_hashes(endpoint)
        
        existing_hashes = self.processed_hashes[endpoint]
        new_records = []
        new_hashes = set()
        
        # Filter out duplicates
        for record in records:
            record_hash = self._get_record_hash(record)
            if record_hash not in existing_hashes:
                new_records.append(record)
                new_hashes.add(record_hash)
                existing_hashes.add(record_hash)
        
        if not new_records:
            logger.info(f"No new records to save for {endpoint} page {page}")
            return 0
        
        endpoint_dir = (self.output_dir/"ingestion"/endpoint)
        endpoint_dir.mkdir(parents=True, exist_ok=True)

        # Save new records
        output_file = endpoint_dir / f"{endpoint}_page_{page:04d}.json"
        try:
            with open(output_file, 'w') as f:
                json.dump({
                    'endpoint': endpoint,
                    'page': page,
                    'record_count': len(new_records),
                    'records': new_records
                }, f, indent=2)
            
            # Update hash storage
            self._save_hashes(endpoint, existing_hashes)
            
            logger.info(f"Saved {len(new_records)} new records for {endpoint} page {page}")
            return len(new_records)
            
        except Exception as e:
            logger.error(f"Failed to save records for {endpoint} page {page}: {e}")
            return 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ingestion statistics"""
        stats = {}
        
        for endpoint_file in self.output_dir.glob("*_page_*.json"):
            try:
                with open(endpoint_file, 'r') as f:
                    data = json.load(f)
                    endpoint = data['endpoint']
                    
                    if endpoint not in stats:
                        stats[endpoint] = {'pages': 0, 'total_records': 0}
                    
                    stats[endpoint]['pages'] += 1
                    stats[endpoint]['total_records'] += data['record_count']
                    
            except Exception as e:
                logger.warning(f"Could not read stats from {endpoint_file}: {e}")
        
        return stats