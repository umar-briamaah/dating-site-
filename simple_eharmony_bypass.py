#!/usr/bin/env python3
"""
Simplified eHarmony Bypass Script
Works with system packages and minimal dependencies
"""

import asyncio
import aiohttp
import json
import time
import random
import logging
import sqlite3
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import hashlib
import hmac
import base64
import requests
from urllib.parse import urlparse

# Performance configuration - will be overridden by config.json
MAX_CONCURRENT_ACCOUNTS = 10
MAX_CONCURRENT_MESSAGES = 25
REQUEST_TIMEOUT = 30
RETRY_ATTEMPTS = 3

# Database configuration
DB_PATH = "tokens.db"

@dataclass
class ProxyConfig:
    """Proxy configuration with health metrics"""
    url: str
    username: Optional[str] = None
    password: Optional[str] = None
    health_score: float = 100.0
    last_check: datetime = None
    success_count: int = 0
    failure_count: int = 0
    
    @property
    def is_healthy(self) -> bool:
        return self.health_score > 50.0 and self.failure_count < 10

@dataclass
class TokenData:
    """Token information with metadata"""
    token: str
    email: str
    password: str
    created_at: datetime
    last_used: datetime
    usage_count: int
    is_valid: bool
    proxy_used: str

class PerformanceMonitor:
    """Performance monitoring and metrics collection"""
    
    def __init__(self):
        self.start_time = time.time()
        self.metrics = {
            'accounts_created': 0,
            'messages_sent': 0,
            'tokens_harvested': 0,
            'errors': 0,
            'success_rate': 0.0
        }
        self.lock = threading.Lock()
    
    def update_metric(self, metric: str, value: int = 1):
        with self.lock:
            if metric in self.metrics:
                if isinstance(self.metrics[metric], int):
                    self.metrics[metric] += value
                else:
                    self.metrics[metric] = value
    
    def get_stats(self) -> Dict:
        elapsed = time.time() - self.start_time
        with self.lock:
            return {
                **self.metrics,
                'elapsed_time': elapsed,
                'accounts_per_minute': (self.metrics['accounts_created'] / elapsed) * 60 if elapsed > 0 else 0,
                'messages_per_minute': (self.metrics['messages_sent'] / elapsed) * 60 if elapsed > 0 else 0
            }

class ProxyManager:
    """Simple proxy management"""
    
    def __init__(self, proxy_list: List[str]):
        self.proxies: List[ProxyConfig] = []
        self.lock = asyncio.Lock()
        self._initialize_proxies(proxy_list)
    
    def _initialize_proxies(self, proxy_list: List[str]):
        for proxy_url in proxy_list:
            if '@' in proxy_url:
                auth, address = proxy_url.split('@')
                username, password = auth.split('://')[1].split(':')
                self.proxies.append(ProxyConfig(
                    url=f"http://{address}",
                    username=username,
                    password=password
                ))
            else:
                self.proxies.append(ProxyConfig(url=proxy_url))
    
    async def get_healthy_proxy(self) -> Optional[ProxyConfig]:
        async with self.lock:
            healthy_proxies = [p for p in self.proxies if p.is_healthy]
            if not healthy_proxies:
                return None
            return random.choice(healthy_proxies)
    
    async def mark_proxy_success(self, proxy: ProxyConfig):
        async with self.lock:
            proxy.success_count += 1
            proxy.health_score = min(100.0, proxy.health_score + 5.0)
            proxy.last_check = datetime.now()
    
    async def mark_proxy_failure(self, proxy: ProxyConfig):
        async with self.lock:
            proxy.failure_count += 1
            proxy.health_score = max(0.0, proxy.health_score - 10.0)
            proxy.last_check = datetime.now()

class TokenManager:
    """Database-backed token management"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self._init_database()
    
    def _init_database(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tokens (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    token TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    usage_count INTEGER DEFAULT 0,
                    is_valid BOOLEAN DEFAULT TRUE,
                    proxy_used TEXT
                )
            """)
            conn.commit()
    
    async def add_token(self, token_data: TokenData):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO tokens 
                (token, email, password, created_at, last_used, usage_count, is_valid, proxy_used)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                token_data.token, token_data.email, token_data.password,
                token_data.created_at, token_data.last_used, token_data.usage_count,
                token_data.is_valid, token_data.proxy_used
            ))
            conn.commit()
    
    async def get_valid_tokens(self, limit: int = 100) -> List[TokenData]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT token, email, password, created_at, last_used, usage_count, is_valid, proxy_used
                FROM tokens WHERE is_valid = TRUE
                ORDER BY last_used ASC
                LIMIT ?
            """, (limit,))
            
            tokens = []
            for row in cursor.fetchall():
                tokens.append(TokenData(
                    token=row[0], email=row[1], password=row[2],
                    created_at=datetime.fromisoformat(row[3]),
                    last_used=datetime.fromisoformat(row[4]),
                    usage_count=row[5], is_valid=row[6], proxy_used=row[7]
                ))
            return tokens
    
    async def mark_token_used(self, token: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                UPDATE tokens 
                SET last_used = CURRENT_TIMESTAMP, usage_count = usage_count + 1
                WHERE token = ?
            """, (token,))
            conn.commit()

class AccountCreator:
    """Account creation using requests library"""
    
    def __init__(self, proxy_manager: ProxyManager, timeout: int = 30):
        self.proxy_manager = proxy_manager
        self.timeout = timeout
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
    
    async def create_account(self) -> Optional[TokenData]:
        proxy = await self.proxy_manager.get_healthy_proxy()
        if not proxy:
            return None
        
        try:
            start_time = time.time()
            
            # Generate account details
            account_data = self._generate_account_data()
            
            # Create account via API
            token = await self._create_account_api(account_data, proxy)
            
            if token:
                await self.proxy_manager.mark_proxy_success(proxy)
                
                return TokenData(
                    token=token,
                    email=account_data['email'],
                    password=account_data['password'],
                    created_at=datetime.now(),
                    last_used=datetime.now(),
                    usage_count=0,
                    is_valid=True,
                    proxy_used=proxy.url
                )
            
        except Exception as e:
            logging.error(f"Account creation failed: {e}")
            await self.proxy_manager.mark_proxy_failure(proxy)
        
        return None
    
    def _generate_account_data(self) -> Dict:
        """Generate realistic account data"""
        domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']
        first_names = ['Alex', 'Jordan', 'Taylor', 'Casey', 'Morgan', 'Riley', 'Quinn']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia']
        
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        domain = random.choice(domains)
        
        return {
            'email': f"{first_name.lower()}{last_name.lower()}{random.randint(100,999)}@{domain}",
            'password': f"P@ssw0rd{random.randint(1000,9999)}",
            'first_name': first_name,
            'last_name': last_name,
            'birth_date': f"{random.randint(1980,2000)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            'gender': random.choice(['M', 'F']),
            'location': f"City{random.randint(1,100)}"
        }
    
    async def _create_account_api(self, account_data: Dict, proxy: ProxyConfig) -> Optional[str]:
        """Create account via API endpoint"""
        try:
            # Simulate account creation API call
            # Replace with actual eHarmony signup endpoint
            signup_url = "https://api.eharmony.com/v1/auth/signup"
            
            payload = {
                'email': account_data['email'],
                'password': account_data['password'],
                'firstName': account_data['first_name'],
                'lastName': account_data['last_name'],
                'birthDate': account_data['birth_date'],
                'gender': account_data['gender'],
                'location': account_data['location']
            }
            
            # Use requests with proxy
            proxies = {
                'http': proxy.url,
                'https': proxy.url
            }
            
            if proxy.username and proxy.password:
                proxies['http'] = f"http://{proxy.username}:{proxy.password}@{proxy.url.split('://')[1]}"
                proxies['https'] = f"http://{proxy.username}:{proxy.password}@{proxy.url.split('://')[1]}"
            
            headers = {
                'User-Agent': random.choice(self.user_agents),
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                signup_url, 
                json=payload, 
                headers=headers,
                proxies=proxies,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('token') or data.get('accessToken')
                
        except Exception as e:
            logging.error(f"API signup failed: {e}")
        
        return None

class MessageSender:
    """Message sending with rate limiting"""
    
    def __init__(self, proxy_manager: ProxyManager, token_manager: TokenManager, max_concurrent: int = 25, timeout: int = 30):
        self.proxy_manager = proxy_manager
        self.token_manager = token_manager
        self.rate_limiter = asyncio.Semaphore(max_concurrent)
        self.timeout = timeout
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
    
    async def send_message(self, token: str, recipient_id: str, 
                          message: str) -> bool:
        async with self.rate_limiter:
            proxy = await self.proxy_manager.get_healthy_proxy()
            if not proxy:
                return False
            
            try:
                # Advanced message headers with spoofing
                headers = self._generate_advanced_headers(token)
                
                # Send message
                success = await self._send_message_api(
                    recipient_id, message, headers, proxy
                )
                
                if success:
                    await self.token_manager.mark_token_used(token)
                    await self.proxy_manager.mark_proxy_success(proxy)
                    return True
                else:
                    await self.proxy_manager.mark_proxy_failure(proxy)
                    
            except Exception as e:
                logging.error(f"Message sending failed: {e}")
                await self.proxy_manager.mark_proxy_failure(proxy)
            
            return False
    
    def _generate_advanced_headers(self, token: str) -> Dict:
        """Generate sophisticated headers for bypassing detection"""
        device_id = str(random.randint(100000000, 999999999))
        timestamp = str(int(time.time() * 1000))
        
        # Generate fake signature for premium bypass
        signature_data = f"{device_id}:{timestamp}:{token}"
        fake_signature = base64.b64encode(
            hmac.new(b"fake_secret", signature_data.encode(), hashlib.sha256).digest()
        ).decode()
        
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'User-Agent': random.choice(self.user_agents),
            'X-Device-ID': device_id,
            'X-Timestamp': timestamp,
            'X-Signature': fake_signature,
            'X-Premium-Status': 'true',
            'X-Client-Version': '2.1.0',
            'X-Platform': 'web',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
    
    async def _send_message_api(self, recipient_id: str, message: str, 
                               headers: Dict, proxy: ProxyConfig) -> bool:
        """Send message via API endpoint"""
        try:
            # Replace with actual eHarmony message endpoint
            message_url = "https://api.eharmony.com/v1/messages/send"
            
            payload = {
                'recipientId': recipient_id,
                'content': message,
                'timestamp': int(time.time() * 1000),
                'type': 'text'
            }
            
            # Use requests with proxy
            proxies = {
                'http': proxy.url,
                'https': proxy.url
            }
            
            if proxy.username and proxy.password:
                proxies['http'] = f"http://{proxy.username}:{proxy.password}@{proxy.url.split('://')[1]}"
                proxies['https'] = f"http://{proxy.username}:{proxy.password}@{proxy.url.split('://')[1]}"
            
            response = requests.post(
                message_url, 
                json=payload, 
                headers=headers,
                proxies=proxies,
                timeout=self.timeout
            )
            
            return response.status_code == 200
                
        except Exception as e:
            logging.error(f"Message API call failed: {e}")
            return False

class SimpleEharmonyBypass:
    """Main orchestrator class"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.proxy_manager = ProxyManager(config['proxies'])
        self.token_manager = TokenManager()
        self.account_creator = AccountCreator(self.proxy_manager, self.config['performance']['request_timeout'])
        self.message_sender = MessageSender(self.proxy_manager, self.token_manager, self.config['performance']['max_concurrent_messages'], self.config['performance']['request_timeout'])
        self.performance_monitor = PerformanceMonitor()
        
        # Use config values for performance settings
        self.max_concurrent_accounts = config['performance']['max_concurrent_accounts']
        self.max_concurrent_messages = config['performance']['max_concurrent_messages']
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('bypass.log'),
                logging.StreamHandler()
            ]
        )
    
    async def run(self):
        """Main execution loop"""
        logging.info("Starting Simple eHarmony Bypass")
        
        # Start background tasks
        tasks = [
            self._account_creation_loop(),
            self._message_sending_loop(),
            self._performance_reporting_loop()
        ]
        
        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            logging.info("Shutting down gracefully...")
    
    async def _account_creation_loop(self):
        """Continuous account creation loop"""
        while True:
            try:
                # Create multiple accounts concurrently
                creation_tasks = []
                for _ in range(self.max_concurrent_accounts):
                    task = asyncio.create_task(self.account_creator.create_account())
                    creation_tasks.append(task)
                
                # Wait for all accounts to be created
                results = await asyncio.gather(*creation_tasks, return_exceptions=True)
                
                # Process results
                for result in results:
                    if isinstance(result, TokenData):
                        await self.token_manager.add_token(result)
                        self.performance_monitor.update_metric('accounts_created')
                        self.performance_monitor.update_metric('tokens_harvested')
                        logging.info(f"Account created: {result.email}")
                    elif isinstance(result, Exception):
                        logging.error(f"Account creation error: {result}")
                        self.performance_monitor.update_metric('errors')
                
                # Wait before next batch
                delay_range = self.config['timing']['account_creation_delay']
                await asyncio.sleep(random.uniform(delay_range[0], delay_range[1]))
                
            except Exception as e:
                logging.error(f"Account creation loop error: {e}")
                await asyncio.sleep(30)
    
    async def _message_sending_loop(self):
        """Continuous message sending loop"""
        while True:
            try:
                # Get valid tokens
                tokens = await self.token_manager.get_valid_tokens(100)
                if not tokens:
                    await asyncio.sleep(30)
                    continue
                
                # Get target recipients
                recipients = self.config.get('target_recipients', [])
                if not recipients:
                    await asyncio.sleep(60)
                    continue
                
                # Send messages concurrently
                message_tasks = []
                for token_data in tokens:
                    for recipient in recipients:
                        message = self._generate_message(recipient)
                        task = asyncio.create_task(
                            self.message_sender.send_message(
                                token_data.token, recipient, message
                            )
                        )
                        message_tasks.append(task)
                
                # Wait for messages to be sent
                results = await asyncio.gather(*message_tasks, return_exceptions=True)
                
                # Process results
                success_count = sum(1 for r in results if r is True)
                self.performance_monitor.update_metric('messages_sent', success_count)
                
                logging.info(f"Sent {success_count} messages successfully")
                
                # Wait before next batch
                delay_range = self.config['timing']['message_sending_delay']
                await asyncio.sleep(random.uniform(delay_range[0], delay_range[1]))
                
            except Exception as e:
                logging.error(f"Message sending loop error: {e}")
                await asyncio.sleep(30)
    
    def _generate_message(self, recipient: str) -> str:
        """Generate personalized messages"""
        messages = [
            f"Hey {recipient}! How's your day going?",
            f"Hi {recipient}, I'd love to chat with you!",
            f"Hello {recipient}! What brings you here?",
            f"Hey there {recipient}! Nice to meet you!",
            f"Hi {recipient}! How are you doing today?"
        ]
        return random.choice(messages)
    
    async def _performance_reporting_loop(self):
        """Performance monitoring and reporting"""
        while True:
            try:
                await asyncio.sleep(300)  # Every 5 minutes
                stats = self.performance_monitor.get_stats()
                
                logging.info("=== Performance Report ===")
                for key, value in stats.items():
                    logging.info(f"{key}: {value}")
                logging.info("=========================")
                
            except Exception as e:
                logging.error(f"Performance reporting error: {e}")

# Configuration
def load_config():
    """Load configuration from config.json file"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("⚠️  config.json not found! Using default configuration.")
        print("Please create config.json with your proxy settings.")
        return {
            'proxies': [],
            'target_recipients': [],
            'performance': {
                'max_concurrent_accounts': 10,
                'max_concurrent_messages': 25,
                'request_timeout': 30
            },
            'timing': {
                'account_creation_delay': [60, 120],
                'message_sending_delay': [30, 60]
            }
        }
    except json.JSONDecodeError:
        print("❌ Error parsing config.json! Please check the file format.")
        return None

# Load configuration
CONFIG = load_config()
if CONFIG is None:
    print("❌ Failed to load configuration. Exiting.")
    exit(1)

# Check if proxies are configured
if not CONFIG.get('proxies'):
    print("⚠️  No proxies configured in config.json!")
    print("Please add your proxy servers to the 'proxies' array.")
    print("Example:")
    print('  "proxies": [')
    print('    "http://username:password@proxy1.example.com:8080"')
    print('  ]')
    exit(1)

if not CONFIG.get('target_recipients'):
    print("⚠️  No target recipients configured in config.json!")
    print("Please add target user IDs to the 'target_recipients' array.")
    exit(1)

print(f"✅ Configuration loaded successfully!")
print(f"   - Proxies: {len(CONFIG['proxies'])} configured")
print(f"   - Targets: {len(CONFIG['target_recipients'])} configured")
print(f"   - Max concurrent accounts: {CONFIG['performance']['max_concurrent_accounts']}")
print(f"   - Max concurrent messages: {CONFIG['performance']['max_concurrent_messages']}")
print()

async def main():
    """Main entry point"""
    bypass = SimpleEharmonyBypass(CONFIG)
    await bypass.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Fatal error: {e}")
        logging.error(f"Fatal error: {e}")
