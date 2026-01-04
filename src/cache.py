import json
import os
from typing import List, Dict


class MessageCache:
    
    def __init__(self, filepath: str = "data/message_cache.json"):
        self.filepath = filepath
        self._ensure_data_dir()
        self._load()
    
    def _ensure_data_dir(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
    
    def _load(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                self.cache = json.load(f)
        else:
            self.cache = {}
    
    def _save(self):
        with open(self.filepath, 'w') as f:
            json.dump(self.cache, indent=2, fp=f)
    
    def add_message(self, recipient_address: str, tx_hash: str, block_number: int):
        address = recipient_address.lower()
        
        if address not in self.cache:
            self.cache[address] = []
        
        message_info = {
            "tx_hash": tx_hash,
            "block_number": block_number
        }
        
        if message_info not in self.cache[address]:
            self.cache[address].append(message_info)
            self._save()
    
    def get_messages(self, recipient_address: str) -> List[Dict]:
        address = recipient_address.lower()
        return self.cache.get(address, [])
    
    def get_last_scanned_block(self, recipient_address: str) -> int:
        messages = self.get_messages(recipient_address)
        if not messages:
            return 0
        
        return max(msg['block_number'] for msg in messages)