import argparse
import sys
from datetime import datetime
from colorama import init, Fore, Style

from .crypto import MessageCrypto
from .blockchain import BlockchainMessenger
from .storage import UserStorage
from .message import Message

init(autoreset=True)


class MessengerCLI:
    
    def __init__(self):
        self.storage = UserStorage()
        self.blockchain = BlockchainMessenger()
        self.crypto = MessageCrypto()
    
    def register(self, name: str):
        print(f"\nRegistering user '{name}'...")
        
        if self.storage.user_exists(name):
            print(f"User '{name}' already exists")
            return
        
        address, private_key, public_key = self.crypto.create_account()
        
        self.storage.add_user(name, address, public_key, private_key)
        
        print(f"\nUser registered!")
        print(f"Name: {name}")
        print(f"Address: {address}")
        print(f"Public key: {public_key[:40]}...")
        print(f"\nIMPORTANT: Get testnet ETH for sending messages:")
        print(f"https://sepoliafaucet.com/")
        print(f"Your address: {address}\n")
    
    def send(self, from_name: str, to_name: str, message_text: str):
        print(f"\nSending message...")
        
        sender = self.storage.get_user(from_name)
        if not sender:
            print(f"User '{from_name}' not found")
            return
        
        recipient = self.storage.get_user(to_name)
        if not recipient:
            print(f"User '{to_name}' not found")
            return
        
        print(f"\nFrom: {from_name} ({sender['address'][:10]}...)")
        print(f"To: {to_name} ({recipient['address'][:10]}...)")
        print(f"Message: \"{message_text}\"")
        
        print(f"\nEncrypting message...")
        encrypted = self.crypto.encrypt_message(message_text, recipient['public_key'])
        print(f"Encrypted: {encrypted[:60]}...")
        
        print(f"\nSigning message...")
        signature = self.crypto.sign_message(message_text, sender['private_key'])
        print(f"Signature: {signature[:60]}...")
        
        message = Message(
            sender_address=sender['address'],
            recipient_address=recipient['address'],
            encrypted_content=encrypted,
            signature=signature
        )
        
        try:
            tx_hash = self.blockchain.send_message(message, sender['private_key'])
            
            print(f"\nMessage sent successfully!")
            print(f"TX Hash: {tx_hash}")
            print(f"Etherscan: https://sepolia.etherscan.io/tx/{tx_hash}\n")
            
        except Exception as e:
            print(f"\nSend error: {e}\n")
    
    def receive(self, name: str):
        print(f"\nGetting messages for '{name}'...")
        
        user = self.storage.get_user(name)
        if not user:
            print(f"User '{name}' not found")
            return
        
        messages = self.blockchain.get_messages_for(user['address'])
        
        if not messages:
            print(f"No messages\n")
            return
        
        print(f"\nMessages found: {len(messages)}\n")
        
        for idx, (tx_hash, message, block_num) in enumerate(messages, 1):
            print(f"{'='*50}")
            print(f"Message #{idx}")
            print(f"{'='*50}")
            
            timestamp = datetime.fromtimestamp(message.timestamp)
            print(f"Time: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"TX Hash: {tx_hash}")
            print(f"Block: {block_num}")
            print(f"Etherscan: https://sepolia.etherscan.io/tx/{tx_hash}")
            
            sender_name, sender_data = self.storage.get_user_by_address(message.sender_address)
            if sender_name:
                print(f"From: {sender_name} ({message.sender_address[:10]}...)")
            else:
                print(f"From: {message.sender_address}")
            
            try:
                decrypted = self.crypto.decrypt_message(
                    message.encrypted_content,
                    user['private_key']
                )
                print(f"\nMessage:")
                print(f'"{decrypted}"')
                
                is_valid = self.crypto.verify_signature(
                    decrypted,
                    message.signature,
                    message.sender_address
                )
                
                if is_valid:
                    print(f"\nSignature is VALID (confirmed from {sender_name or 'sender'})")
                else:
                    print(f"\nWARNING: Signature is INVALID!")
                
            except Exception as e:
                print(f"\nDecryption error: {e}")
            
            print()
    
    def verify(self, tx_hash: str):
        print(f"\nVerifying message...")
        print(f"TX Hash: {tx_hash}\n")
        
        message = self.blockchain.get_transaction(tx_hash)
        
        if not message:
            print(f"Message not found\n")
            return
        
        sender_name, sender_data = self.storage.get_user_by_address(message.sender_address)
        recipient_name, recipient_data = self.storage.get_user_by_address(message.recipient_address)
        
        print(f"{'='*50}")
        print(f"Message Information")
        print(f"{'='*50}")
        
        if message.timestamp:
            timestamp = datetime.fromtimestamp(message.timestamp)
            print(f"Time: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if sender_name:
            print(f"From: {sender_name} ({message.sender_address})")
        else:
            print(f"From: {message.sender_address}")
        
        if recipient_name:
            print(f"To: {recipient_name} ({message.recipient_address})")
        else:
            print(f"To: {message.recipient_address}")
        
        if recipient_data:
            try:
                decrypted = self.crypto.decrypt_message(
                    message.encrypted_content,
                    recipient_data['private_key']
                )
                print(f"\nMessage: \"{decrypted}\"")
                
                is_valid = self.crypto.verify_signature(
                    decrypted,
                    message.signature,
                    message.sender_address
                )
                
                print(f"\nSignature verification:")
                if is_valid:
                    print(f"VALID - Message is really from {sender_name or message.sender_address}")
                else:
                    print(f"INVALID - Signature doesn't match sender!")
                
            except Exception as e:
                print(f"\nCannot decrypt (no private key)")
                print(f"Message encrypted: {message.encrypted_content[:60]}...")
        else:
            print(f"\nRecipient not registered in system")
            print(f"Message encrypted: {message.encrypted_content[:60]}...")
        
        print(f"{'='*50}\n")
    
    def list_users(self):
        self.storage.list_users()


def main():
    
    print(f"\n{'='*50}")
    print(f"  Secure Blockchain Messenger")
    print(f"  Encryption: ECIES (secp256k1)")
    print(f"  Signature: ECDSA")
    print(f"  Blockchain: Ethereum Sepolia")
    print(f"{'='*50}\n")
    
    parser = argparse.ArgumentParser(
        description='Secure blockchain messenger with encryption'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    register_parser = subparsers.add_parser('register', help='Register new user')
    register_parser.add_argument('name', help='Username (example: alice)')
    
    send_parser = subparsers.add_parser('send', help='Send message')
    send_parser.add_argument('--from', dest='from_name', required=True, help='Sender name')
    send_parser.add_argument('--to', dest='to_name', required=True, help='Recipient name')
    send_parser.add_argument('--message', required=True, help='Message text')
    
    receive_parser = subparsers.add_parser('receive', help='Receive messages')
    receive_parser.add_argument('name', help='Recipient name')
    
    verify_parser = subparsers.add_parser('verify', help='Verify message')
    verify_parser.add_argument('tx_hash', help='Transaction hash')
    
    subparsers.add_parser('list', help='Show all users')
    
    args = parser.parse_args()
    
    try:
        cli = MessengerCLI()
        
        if args.command == 'register':
            cli.register(args.name)
        
        elif args.command == 'send':
            cli.send(args.from_name, args.to_name, args.message)
        
        elif args.command == 'receive':
            cli.receive(args.name)
        
        elif args.command == 'verify':
            cli.verify(args.tx_hash)
        
        elif args.command == 'list':
            cli.list_users()
        
        else:
            parser.print_help()
    
    except KeyboardInterrupt:
        print(f"\n\nInterrupted by user\n")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nError: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()