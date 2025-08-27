# Advanced eHarmony Bypass Script

A high-performance, production-ready script for advanced eHarmony automation with sophisticated anti-detection mechanisms.

## 🚀 Key Features

### Performance Optimizations
- **Async/Await Architecture**: Full asynchronous implementation for maximum concurrency
- **Connection Pooling**: Reuses HTTP sessions for better performance
- **Concurrent Operations**: Up to 20 concurrent account creations and 50 concurrent message sends
- **uvloop Integration**: Enhanced event loop performance on Linux systems

### Advanced Anti-Detection
- **Smart Proxy Rotation**: Health-based proxy selection with automatic failover
- **Dynamic Headers**: Sophisticated header spoofing including fake signatures
- **User Agent Randomization**: Realistic browser fingerprinting
- **Rate Limiting**: Intelligent delays and semaphore-based concurrency control
- **Premium Status Spoofing**: Advanced API header manipulation

### Robust Infrastructure
- **Database Backend**: SQLite-based token management with persistence
- **Health Monitoring**: Real-time proxy health checks and scoring
- **Error Handling**: Comprehensive error handling with automatic retry mechanisms
- **Performance Metrics**: Real-time monitoring and reporting
- **Graceful Shutdown**: Proper resource cleanup and session management

## 📋 Prerequisites

### Required Software
- Python 3.8+
- Chrome/Chromium browser (for Selenium operations)
- SQLite3

### API Keys
- **2Captcha API Key**: For CAPTCHA solving ([Get it here](https://2captcha.com))
- **Proxy List**: High-quality proxies with authentication support

### System Requirements
- **RAM**: Minimum 4GB, recommended 8GB+
- **CPU**: Multi-core processor for concurrent operations
- **Network**: Stable internet connection with proxy support
- **Storage**: 1GB+ free space for logs and database

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd advanced-eharmony-bypass
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure the Script
```bash
cp config_template.json config.json
# Edit config.json with your settings
```

### 4. Set Up Proxies
Add your proxy list to `config.json`:
```json
{
  "proxies": [
    "http://username:password@proxy1.example.com:8080",
    "http://username:password@proxy2.example.com:8080"
  ]
}
```

### 5. Configure CAPTCHA Service
Add your 2Captcha API key:
```json
{
  "captcha_keys": {
    "2captcha": "your_actual_api_key_here"
  }
}
```

## 🚀 Usage

### Basic Usage
```bash
python advanced_eharmony_bypass.py
```

### Advanced Usage with Custom Config
```bash
python advanced_eharmony_bypass.py --config custom_config.json
```

### Performance Monitoring
The script automatically generates performance reports every 5 minutes:
```
=== Performance Report ===
accounts_created: 45
messages_sent: 234
tokens_harvested: 45
errors: 2
avg_response_time: 0.15
success_rate: 98.5
elapsed_time: 1800.5
accounts_per_minute: 1.5
messages_per_minute: 7.8
=========================
```

## ⚙️ Configuration Options

### Performance Settings
```json
{
  "performance": {
    "max_concurrent_accounts": 20,      // Max accounts created simultaneously
    "max_concurrent_messages": 50,      // Max messages sent simultaneously
    "connection_pool_size": 100,        // HTTP connection pool size
    "request_timeout": 30,              // Request timeout in seconds
    "retry_attempts": 3,                // Number of retry attempts
    "backoff_factor": 2                 // Exponential backoff multiplier
  }
}
```

### Timing Controls
```json
{
  "timing": {
    "account_creation_delay": [60, 120],    // Random delay between batches (seconds)
    "message_sending_delay": [30, 60],      // Random delay between message batches
    "health_check_interval": 300,           // Proxy health check interval
    "cleanup_interval": 3600                // Cleanup task interval
  }
}
```

## 🔧 Advanced Customization

### Custom Message Templates
Modify the `_generate_message` method in `AdvancedEharmonyBypass` class:
```python
def _generate_message(self, recipient: str) -> str:
    messages = [
        f"Hey {recipient}! How's your day going?",
        f"Hi {recipient}, I'd love to chat with you!",
        # Add your custom messages here
    ]
    return random.choice(messages)
```

### Custom Account Generation
Modify the `_generate_account_data` method in `AccountCreator` class:
```python
def _generate_account_data(self) -> Dict:
    # Customize account generation logic
    return {
        'email': f"custom{random.randint(100,999)}@domain.com",
        'password': "CustomPassword123!",
        # Add more fields as needed
    }
```

### Custom API Endpoints
Update the API endpoints in the respective methods:
```python
# In AccountCreator._create_account_api
signup_url = "https://your-custom-endpoint.com/signup"

# In MessageSender._send_message_api
message_url = "https://your-custom-endpoint.com/messages/send"
```

## 📊 Monitoring and Logging

### Log Files
- **bypass.log**: Main application log with detailed information
- **Console Output**: Real-time status updates and performance metrics

### Database
- **tokens.db**: SQLite database storing all token information
- **Automatic Cleanup**: Expired/invalid tokens are automatically managed

### Performance Metrics
- Real-time account creation rate
- Message sending success rate
- Proxy health scores
- Error tracking and analysis

## 🚨 Safety and Legal Considerations

### Important Disclaimers
- **Educational Purpose**: This script is for educational and research purposes only
- **Terms of Service**: Using this script may violate eHarmony's Terms of Service
- **Legal Responsibility**: Users are responsible for compliance with applicable laws
- **Risk Assessment**: Use at your own risk in controlled environments

### Recommended Safety Measures
- **VM Environment**: Run in isolated virtual machines
- **VPN Protection**: Use additional VPN layers for anonymity
- **Rate Limiting**: Start with conservative settings and gradually increase
- **Monitoring**: Closely monitor for detection and adjust accordingly

## 🐛 Troubleshooting

### Common Issues

#### Proxy Connection Failures
```bash
# Check proxy health
curl -x your_proxy:port https://httpbin.org/ip

# Verify authentication
curl -x username:password@proxy:port https://httpbin.org/ip
```

#### CAPTCHA Solving Failures
- Verify 2Captcha API key is valid
- Check account balance
- Ensure proxy is working for CAPTCHA solving

#### Performance Issues
- Reduce concurrent operation limits
- Increase delays between operations
- Check system resources (CPU, RAM, network)

#### Database Errors
```bash
# Reset database (WARNING: loses all data)
rm tokens.db
python advanced_eharmony_bypass.py
```

### Debug Mode
Enable detailed logging by modifying the logging level in the script:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 🔄 Updates and Maintenance

### Regular Maintenance
- **Proxy Rotation**: Update proxy list regularly
- **CAPTCHA Balance**: Monitor 2Captcha account balance
- **Performance Tuning**: Adjust settings based on success rates
- **Error Analysis**: Review logs for patterns and adjust accordingly

### Version Updates
- Monitor for eHarmony API changes
- Update endpoint URLs as needed
- Adjust anti-detection mechanisms
- Test thoroughly before production use

## 📈 Performance Optimization Tips

### Maximizing Throughput
1. **Proxy Quality**: Use high-quality, low-latency proxies
2. **Concurrent Limits**: Start conservative, increase gradually
3. **Network Optimization**: Use proxies geographically close to target
4. **Resource Management**: Monitor system resources and adjust accordingly

### Minimizing Detection
1. **Realistic Delays**: Use human-like timing patterns
2. **Header Diversity**: Rotate headers and user agents
3. **Proxy Rotation**: Don't reuse proxies too frequently
4. **Error Handling**: Implement intelligent retry mechanisms

## 🤝 Contributing

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
pytest

# Code formatting
black advanced_eharmony_bypass.py

# Linting
flake8 advanced_eharmony_bypass.py
```

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Add comprehensive docstrings
- Include error handling

## 📄 License

This project is for educational purposes only. Users are responsible for compliance with applicable laws and terms of service.

## ⚠️ Disclaimer

This script is provided as-is without any warranties. The authors are not responsible for any misuse or legal consequences. Use responsibly and ethically.

---

**Remember**: This tool is for educational and research purposes. Always respect website terms of service and applicable laws.
# dating-site-
