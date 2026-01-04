from ecies import encrypt, decrypt
from eth_account import Account
from eth_account.messages import encode_defunct
from coincurve import PrivateKey


class MessageCrypto:
    
    @staticmethod
    def encrypt_message(message: str, recipient_public_key_hex: str) -> str:
        if recipient_public_key_hex.startswith('0x'):
            recipient_public_key_hex = recipient_public_key_hex[2:]
        
        recipient_public_key_bytes = bytes.fromhex(recipient_public_key_hex)
        encrypted = encrypt(recipient_public_key_bytes, message.encode())
        
        return encrypted.hex()
    
    @staticmethod
    def decrypt_message(encrypted_hex: str, private_key_hex: str) -> str:
        encrypted_bytes = bytes.fromhex(encrypted_hex)
        
        if private_key_hex.startswith('0x'):
            private_key_hex = private_key_hex[2:]
        
        private_key_bytes = bytes.fromhex(private_key_hex)
        decrypted = decrypt(private_key_bytes, encrypted_bytes)
        
        return decrypted.decode()
    
    @staticmethod
    def sign_message(message: str, private_key_hex: str) -> str:
        if private_key_hex.startswith('0x'):
            private_key_hex = private_key_hex[2:]
        
        account = Account.from_key(private_key_hex)
        message_hash = encode_defunct(text=message)
        signed = account.sign_message(message_hash)
        
        return signed.signature.hex()
    
    @staticmethod
    def verify_signature(message: str, signature_hex: str, sender_address: str) -> bool:
        try:
            if signature_hex.startswith('0x'):
                signature_hex = signature_hex[2:]
            
            message_hash = encode_defunct(text=message)
            recovered_address = Account.recover_message(
                message_hash,
                signature=bytes.fromhex(signature_hex)
            )
            
            return recovered_address.lower() == sender_address.lower()
            
        except Exception as e:
            print(f"Error verify: {e}")
            return False
    
    @staticmethod
    def create_account():
        account = Account.create()
        private_key_hex = account.key.hex()
        
        private_key_obj = PrivateKey(account.key)
        public_key_bytes = private_key_obj.public_key.format(compressed=False)
        public_key_hex = public_key_bytes.hex()
        
        return account.address, private_key_hex, public_key_hex