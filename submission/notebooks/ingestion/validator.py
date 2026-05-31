import logging
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class DataValidator:
    """Validates API response payloads and quarantines malformed records"""
    
    def __init__(self, quarantine_dir: str = "quarantine"):
        self.quarantine_dir = quarantine_dir
        self.schemas = {}
        
    def set_schema(self, endpoint: str, schema: Dict[str, Any]) -> None:
        """Set expected schema for an endpoint"""
        self.schemas[endpoint] = schema
        
    def validate_record(self, endpoint: str, record: Dict[str, Any]) -> bool:
        """Validate a single record against expected schema"""
        if endpoint not in self.schemas:
            logger.warning(f"No schema available for endpoint {endpoint}")
            return True
            
        schema = self.schemas[endpoint]
        expected_columns = schema.get('columns', [])
        
        # Check if all expected columns are present
        missing_columns = []
        for col in expected_columns:
            if col not in record:
                missing_columns.append(col)
        
        if missing_columns:
            logger.warning(f"Record missing columns {missing_columns}: {record}")
            return False
            
        # Basic type validation could be added here
        return True
    
    def validate_batch(self, endpoint: str, records: List[Dict[str, Any]]) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Validate a batch of records, return (valid_records, invalid_records)"""
        valid_records = []
        invalid_records = []
        
        for record in records:
            if self.validate_record(endpoint, record):
                valid_records.append(record)
            else:
                invalid_records.append(record)
        
        if invalid_records:
            self._quarantine_records(endpoint, invalid_records)
            
        return valid_records, invalid_records
    
    def _quarantine_records(self, endpoint: str, records: List[Dict[str, Any]]) -> None:
        """Save invalid records to quarantine directory"""
        try:
            from pathlib import Path
            quarantine_path = Path(self.quarantine_dir)
            quarantine_path.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = quarantine_path / f"{endpoint}_quarantine_{timestamp}.json"
            
            with open(filename, 'w') as f:
                json.dump({
                    'endpoint': endpoint,
                    'timestamp': timestamp,
                    'invalid_records': records
                }, f, indent=2)
                
            logger.warning(f"Quarantined {len(records)} invalid records to {filename}")
            
        except Exception as e:
            logger.error(f"Failed to quarantine records: {e}")