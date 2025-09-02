# 🌌 Cosmos Rewards Calculator

A powerful tool to calculate staking rewards across multiple Cosmos chains and convert them to USD values using real-time prices from Osmosis pools.

## ✨ Features

- **Multi-chain Support**: Currently supports AKT, ATOM, TIA, SAGA, and easily extensible
- **Real-time Pricing**: Automatic price fetching from Osmosis pools
- **Configurable Addresses**: Add your own addresses for each chain
- **Threshold Filtering**: Set minimum USD thresholds to filter significant rewards
- **Error Handling**: Robust error handling for network issues and CLI failures
- **Clean Output**: Beautiful, formatted output with emojis and clear tables

## 🚀 Quick Start

### Prerequisites

1. **Python 3.7+** installed on your system
2. **Osmosis CLI** for price fetching
3. **Chain-specific CLIs** for the chains you want to monitor

### Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd cosmos-rewards-calculator
```

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

3. Install required CLI tools:

#### Osmosis CLI (Required for all chains)
```bash
# Install Osmosis CLI
curl -sL https://get.osmosis.zone/install | bash
```

#### Chain-specific CLIs
```bash
# Akash (AKT)
curl -sL https://get.akash.network/install | bash

# Cosmos Hub (ATOM)
curl -sL https://get.cosmos.network/install | bash

# Celestia (TIA)
curl -sL https://get.celestia.org/install | bash

# Saga (SAGA)
curl -sL https://get.saga.network/install | bash
```

### Usage

1. **Configure your addresses** in `cosmos_rewards_calculator.py` (see Configuration section below)

2. **Run the calculator**:
```bash
python3 cosmos_rewards_calculator.py
```

## ⚙️ Configuration

### Adding Your Addresses

Edit the `addresses` dictionary in each chain configuration:

```python
'AKT': ChainConfig(
    name='AKT',
    cli_command='akash',
    node_url="https://akash-rpc.polkachu.com:443",
    denom_factor=1_000_000,
    pool_id="1301",
    addresses={
        # Replace with your actual addresses
        "akash1your_address_here": "My Staking Wallet",
        "akash1another_address": "My Validator Rewards",
        "akash1third_address": "My Delegation Account",
    }
),
```

### Setting Thresholds

Configure minimum USD values for significant rewards:

```python
self.THRESHOLDS = {
    'AKT': Decimal('100'),    # Show rewards >= $100
    'ATOM': Decimal('50'),    # Show rewards >= $50
    'TIA': Decimal('25'),     # Show rewards >= $25
    'SAGA': Decimal('10'),    # Show rewards >= $10
}
```

## 🔗 Adding New Chains

### Step 1: Find Chain Information

1. **RPC Endpoint**: Find a public RPC endpoint for your chain
2. **CLI Command**: Identify the CLI command name (e.g., `osmosisd`, `gaiad`)
3. **Pool ID**: Find the Osmosis pool ID for your token (if it exists)
4. **Denom Factor**: Determine the smallest unit (usually 1,000,000 for 6 decimals)

### Step 2: Add Chain Configuration

Copy an existing chain configuration and modify it:

```python
'NEW_CHAIN': ChainConfig(
    name='NEW_CHAIN',
    cli_command='new-chain-cli',  # Replace with actual CLI command
    node_url="https://your-chain-rpc.com:443",
    denom_factor=1_000_000,      # Adjust based on token decimals
    pool_id="1234",              # Osmosis pool ID (if available)
    addresses={
        "new_chain_address_here": "Description",
        "another_address": "Another Description",
    }
),
```

### Step 3: Add Threshold

```python
self.THRESHOLDS = {
    # ... existing thresholds ...
    'NEW_CHAIN': Decimal('100'),
}
```

### Step 4: Add Chain-Specific Processing (if needed)

If your chain has a different rewards data structure, add custom processing logic in the `get_staking_rewards` method:

```python
elif chain.name == 'NEW_CHAIN':
    # Custom processing for your chain
    total_data = data.get("total")
    if total_data and isinstance(total_data, list):
        for reward in total_data:
            if isinstance(reward, dict) and reward.get("denom") == "unewchain":
                total_amount += Decimal(reward["amount"])
```

### Example: Adding Osmosis (OSMO)

```python
'OSMO': ChainConfig(
    name='OSMO',
    cli_command='osmosisd',
    node_url="https://osmosis-rpc.polkachu.com:443",
    denom_factor=1_000_000,
    pool_id="1",  # OSMO/USDC pool
    addresses={
        "osmo1your_address": "My OSMO Staking",
    }
),
```

## 📊 Output Example

```
🌌 Cosmos Rewards Calculator
==================================================

📊 Current Token Prices:
  AKT: $1.135
  ATOM: $4.501
  TIA: $1.598
  SAGA: $0.239

🔄 Processing rewards...

💰 Significant Rewards (Above Threshold):
------------------------------------------------------------
Description                Chain          USDC
------------------------------------------------------------
My Staking Wallet         AKT    $     207.69
Validator Rewards         ATOM   $     110.17
Delegation Account        ATOM   $     104.75
Staking Rewards           AKT    $     101.19
------------------------------------------------------------

📈 Total Portfolio Value: $1367.39

Chain Breakdown:
  AKT: $602.25
  ATOM: $609.34
  TIA: $131.79
  SAGA: $24.01
```

## 🛠️ Troubleshooting

### Common Issues

1. **CLI Command Not Found**
   - Install the required CLI tool for your chain
   - Ensure it's in your PATH

2. **Price Fetching Failed**
   - Check if Osmosis CLI is installed
   - Verify internet connection
   - Check if the pool ID is correct

3. **Rewards Query Failed**
   - Verify the RPC endpoint is accessible
   - Check if the address format is correct
   - Ensure the chain CLI is working

4. **JSON Parsing Errors**
   - The script will show raw output for debugging
   - Check if the chain's API response format has changed

### Debug Mode

For detailed debugging, you can modify the script to show more verbose output by adding print statements in the `get_staking_rewards` method.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your new chain or improvement
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built for the Cosmos ecosystem
- Uses public RPC endpoints and Osmosis pools
- Inspired by the need for multi-chain reward tracking

## 📞 Support

If you encounter issues or have questions:

1. Check the troubleshooting section above
2. Search existing issues in the repository
3. Create a new issue with detailed information
4. Include your chain configuration and error messages

---

**Happy staking! 🌟**
