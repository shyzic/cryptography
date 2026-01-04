from web3 import Web3
from eth_account import Account
from typing import List, Optional
import os
from dotenv import load_dotenv
from .message import Message
from .cache import MessageCache

load_dotenv()


class BlockchainMessenger:
    
    def __init__(self):
        rpc_url = os.getenv('SEPOLIA_RPC_URL')
        if not rpc_url:
            raise ValueError("SEPOLIA_RPC_URL not found in .env file")
        
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.cache = MessageCache()
        
        if not self.w3.is_connected():
            raise ConnectionError("Cannot connect to Ethereum")
        
        print(f"Connected to Ethereum Sepolia")
        print(f"Current block: {self.w3.eth.block_number}")
    
    def send_message(self, message: Message, sender_private_key: str) -> str:
        account = Account.from_key(sender_private_key)
        
        balance = self.w3.eth.get_balance(account.address)
        balance_eth = self.w3.from_wei(balance, 'ether')
        
        print(f"\nSender balance: {balance_eth} ETH")
        
        if balance == 0:
            raise ValueError(
                f"Not enough ETH to send transaction!\n"
                f"Get testnet ETH: https://sepoliafaucet.com/"
            )
        
        data_hex = message.to_hex()
        
        gas_estimate = self.w3.eth.estimate_gas({
            'from': account.address,
            'to': message.recipient_address,
            'data': data_hex
        })
        
        gas_price = self.w3.eth.gas_price
        tx_cost_wei = gas_estimate * gas_price
        tx_cost_eth = self.w3.from_wei(tx_cost_wei, 'ether')
        
        print(f"Gas estimate: {gas_estimate}")
        print(f"Transaction cost: ~{tx_cost_eth:.6f} ETH")
        
        transaction = {
            'from': account.address,
            'to': message.recipient_address,
            'value': 0,
            'gas': gas_estimate,
            'gasPrice': gas_price,
            'nonce': self.w3.eth.get_transaction_count(account.address),
            'data': data_hex,
            'chainId': int(os.getenv('CHAIN_ID', 11155111))
        }
        
        signed_txn = self.w3.eth.account.sign_transaction(
            transaction,
            sender_private_key
        )
        
        print(f"\nSending transaction...")
        raw_tx = signed_txn.rawTransaction if hasattr(signed_txn, 'rawTransaction') else signed_txn.raw_transaction
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        
        print(f"Transaction sent!")
        print(f"TX Hash: {tx_hash.hex()}")
        
        print(f"Waiting for confirmation...")
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
        
        if receipt['status'] == 1:
            print(f"Transaction confirmed in block {receipt['blockNumber']}")
            
            self.cache.add_message(
                message.recipient_address,
                tx_hash.hex(),
                receipt['blockNumber']
            )
        else:
            print(f"Transaction failed")
        
        return tx_hash.hex()
    
    def get_messages_for(self, recipient_address: str) -> List[tuple]:
        print(f"\nSearching messages for {recipient_address[:10]}...")
        
        cached_messages_info = self.cache.get_messages(recipient_address)
        print(f"In cache: {len(cached_messages_info)} messages")
        
        last_scanned = self.cache.get_last_scanned_block(recipient_address)
        current_block = self.w3.eth.block_number
        
        if last_scanned == 0:
            last_scanned = max(0, current_block - 400)
            print(f"Cache empty - scanning last 400 blocks only")
        
        new_blocks_to_scan = current_block - last_scanned
        
        if new_blocks_to_scan == 0:
            print(f"All blocks already scanned")
            print(f"Current block: {current_block}\n")
        else:
            print(f"Scanning new blocks: {last_scanned + 1} -> {current_block}")
            print(f"New blocks to scan: {new_blocks_to_scan}")
        
        messages = []
        
        for msg_info in cached_messages_info:
            try:
                message = self.get_transaction(msg_info['tx_hash'])
                if message:
                    messages.append((
                        msg_info['tx_hash'],
                        message,
                        msg_info['block_number']
                    ))
            except:
                pass
        
        print(f"Loaded from cache: {len(messages)} messages")
        
        if new_blocks_to_scan > 0:
            recipient_address_lower = recipient_address.lower()
            blocks_scanned = 0
            new_messages_found = 0
            
            for block_num in range(last_scanned + 1, current_block + 1):
                blocks_scanned += 1
                
                if blocks_scanned % 50 == 0:
                    progress = (blocks_scanned / new_blocks_to_scan) * 100
                    print(f"Progress: {progress:.0f}% | Block {block_num} | Found: {new_messages_found}", end='\r')
                
                try:
                    block = self.w3.eth.get_block(block_num, full_transactions=True)
                    
                    for tx in block.get('transactions', []):
                        tx_to = tx.get('to')
                        
                        if tx_to and tx_to.lower() == recipient_address_lower:
                            if tx.get('input') and tx['input'] != '0x':
                                
                                input_data = tx['input']
                                if hasattr(input_data, 'hex'):
                                    input_data = input_data.hex()
                                elif isinstance(input_data, bytes):
                                    input_data = '0x' + input_data.hex()
                                
                                try:
                                    message = Message.from_hex(input_data)
                                    message.timestamp = block['timestamp']
                                    
                                    tx_hash = tx['hash'].hex()
                                    
                                    messages.append((
                                        tx_hash,
                                        message,
                                        block_num
                                    ))
                                    
                                    self.cache.add_message(
                                        recipient_address,
                                        tx_hash,
                                        block_num
                                    )
                                    
                                    new_messages_found += 1
                                    
                                except:
                                    pass
                except:
                    pass
            
            print(" " * 100, end='\r')
            print(f"New messages found: {new_messages_found}")
        messages.sort(key=lambda x: x[1].timestamp)
        
        print(f"\nTotal messages: {len(messages)}\n")
        
        return messages
    
    def get_transaction(self, tx_hash: str) -> Optional[Message]:
        try:
            if not tx_hash.startswith('0x'):
                tx_hash = '0x' + tx_hash
            
            tx = self.w3.eth.get_transaction(tx_hash)
            
            if not tx:
                return None
            
            input_data = tx.get('input')
            if input_data:
                if hasattr(input_data, 'hex'):
                    input_data = input_data.hex()
                if isinstance(input_data, bytes):
                    input_data = '0x' + input_data.hex()
            
            if not input_data or input_data == '0x':
                return None
            
            message = Message.from_hex(input_data)
            
            if tx.get('blockNumber'):
                block = self.w3.eth.get_block(tx['blockNumber'])
                message.timestamp = block['timestamp']
            
            return message
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return None