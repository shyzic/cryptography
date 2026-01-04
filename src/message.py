import json
from dataclasses import dataclass, asdict


@dataclass
class Message:
    sender_address: str
    recipient_address: str
    encrypted_content: str
    signature: str
    timestamp: int = 0
    
    def to_json(self) -> str:
        return json.dumps(asdict(self))
    
    @staticmethod
    def from_json(json_str: str) -> 'Message':
        data = json.loads(json_str)
        return Message(**data)
    
    def to_hex(self) -> str:
        json_str = self.to_json()
        return '0x' + json_str.encode().hex()
    
    @staticmethod
    def from_hex(hex_str: str) -> 'Message':
        if hex_str.startswith('0x'):
            hex_str = hex_str[2:]
        
        json_str = bytes.fromhex(hex_str).decode()
        return Message.from_json(json_str)