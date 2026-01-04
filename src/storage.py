import json
import os
from typing import Dict, Optional


class UserStorage:
    
    def __init__(self, filepath: str = "data/users.json"):
        self.filepath = filepath
        self._ensure_data_dir()
        self._load()
    
    def _ensure_data_dir(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
    
    def _load(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                self.users = json.load(f)
        else:
            self.users = {}
    
    def _save(self):
        with open(self.filepath, 'w') as f:
            json.dump(self.users, indent=2, fp=f)
    
    def add_user(self, name: str, address: str, public_key: str, private_key: str):
        self.users[name] = {
            "address": address,
            "public_key": public_key,
            "private_key": private_key
        }
        self._save()
        print(f"User {name} added")
        print(f"Address: {address}")
    
    def get_user(self, name: str) -> Optional[Dict]:
        return self.users.get(name)
    
    def get_user_by_address(self, address: str) -> Optional[tuple]:
        address = address.lower()
        for name, data in self.users.items():
            if data["address"].lower() == address:
                return name, data
        return None, None
    
    def list_users(self):
        if not self.users:
            print("No users registered")
            return
        
        print("\nRegistered users:")
        for name, data in self.users.items():
            print(f"  - {name}: {data['address']}")
    
    def user_exists(self, name: str) -> bool:
        return name in self.users