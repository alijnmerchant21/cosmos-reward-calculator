#!/usr/bin/env python3
"""
Cosmos Rewards Calculator
A tool to calculate staking rewards across multiple Cosmos chains and convert them to USD values.

Usage:
    python3 cosmos_rewards_calculator.py

Features:
- Multi-chain support (AKT, ATOM, TIA, SAGA, and more)
- Automatic price fetching from Osmosis pools
- Configurable address lists for each chain
- Threshold-based filtering for significant rewards
- Easy to add new chains and addresses
"""

import subprocess
import json
from dataclasses import dataclass
from typing import Dict, List, Optional
from decimal import Decimal
import sys

@dataclass
class ChainConfig:
    name: str
    cli_command: str
    node_url: str
    denom_factor: int
    pool_id: str
    addresses: Dict[str, str]

@dataclass
class Reward:
    identifier: str
    chain: str
    amount: Decimal
    usdc_value: Decimal

class CosmosRewardsCalculator:
    def __init__(self):
        # Configure your thresholds for significant rewards (in USD)
        self.THRESHOLDS = {
            'AKT': Decimal('100'),
            'ATOM': Decimal('100'),
            'TIA': Decimal('100'),
            'SAGA': Decimal('100'),
        }
        
        # Osmosis RPC endpoint for price fetching
        self.OSMOSIS_NODE_URL = "https://osmosis-rpc.polkachu.com:443"
        
        # Configure your chains here
        # Add new chains by copying an existing configuration and modifying it
        self.chains = {
            'AKT': ChainConfig(
                name='AKT',
                cli_command='akash',
                node_url="https://akash-rpc.polkachu.com:443",
                denom_factor=1_000_000,
                pool_id="1301",
                addresses={
                    # Add your AKT addresses here
                    # Format: "address": "description"
                    "akash152czmdxf2fyv3dagfecegak5s9ky3x7frqdeps": "My AKT Address 1",
                    "akash1prgqzrjr2hnyhek8ld77t5jkz5k8pcz37afurm": "My AKT Address 2",
                }
            ),
            'ATOM': ChainConfig(
                name='ATOM',
                cli_command='gaiad',
                node_url="https://cosmos-rpc.polkachu.com:443",
                denom_factor=1_000_000,
                pool_id="1251",
                addresses={
                    # Add your ATOM addresses here
                    "cosmos1e0rtfd6jympclaksprswafvqxhm7vywggm76h4": "My ATOM Address 1",
                    "cosmos1tw88m6c6tr8pql3wncqd4f8qy4rvrrrk6nzezx": "My ATOM Address 2",
                }
            ),
            'TIA': ChainConfig(
                name='TIA',
                cli_command='celestia-appd',
                node_url="https://celestia-rpc.polkachu.com:443",
                denom_factor=1_000_000,
                pool_id="1247",
                addresses={
                    # Add your TIA addresses here
                    "celestia1v6tpg36sfqrc737splcj2zykzfz64r6mhd82qk": "My TIA Address 1",
                    "celestia1kmevdfacqjuhwut357aeqfgsawfll36nvxrth9": "My TIA Address 2",
                }
            ),
            'SAGA': ChainConfig(
                name='SAGA',
                cli_command='sscd',
                node_url="https://saga-rpc.polkachu.com:443",
                denom_factor=1_000_000,
                pool_id="1671",
                addresses={
                    # Add your SAGA addresses here
                    "saga1e0rtfd6jympclaksprswafvqxhm7vywgkg8gsn": "My SAGA Address 1",
                    "saga1v6tpg36sfqrc737splcj2zykzfz64r6mc50gaa": "My SAGA Address 2",
                }
            )
        }

    def get_price(self, chain: ChainConfig) -> Optional[Decimal]:
        """Get token price from Osmosis pool."""
        try:
            command = [
                "osmosisd", "q", "poolmanager", "pool", 
                chain.pool_id, 
                "--node", self.OSMOSIS_NODE_URL, 
                "--output", "json"
            ]
            
            if not self._check_command_exists("osmosisd"):
                print(f"Error: osmosisd command not found. Please install Osmosis CLI.")
                return None
                
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            sqrt_price = Decimal(data['pool']['current_sqrt_price'])
            price = sqrt_price * sqrt_price
            return price
        except Exception as e:
            print(f"Error fetching {chain.name} price: {e}")
            return None

    def get_staking_rewards(self, chain: ChainConfig, address: str) -> Decimal:
        """Get staking rewards for an address."""
        try:
            if not self._check_command_exists(chain.cli_command):
                print(f"Error: {chain.cli_command} not found. Please install {chain.name} CLI.")
                return Decimal(0)
            
            command = [
                chain.cli_command, "q", "distribution", "rewards",
                address, "--node", chain.node_url, "--output", "json"
            ]
            
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            
            # Check if command failed
            if result.returncode != 0:
                print(f"CLI command failed for {chain.name} address {address}: {result.stderr}")
                return Decimal(0)
            
            # Check if stdout is empty or contains error
            if not result.stdout.strip():
                print(f"No output from CLI command for {chain.name} address {address}")
                return Decimal(0)
            
            # Try to parse JSON, but handle potential errors gracefully
            try:
                data = json.loads(result.stdout)
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON for {chain.name} address {address}: {e}")
                print(f"Raw output: {result.stdout[:200]}...")  # Show first 200 chars
                return Decimal(0)
            
            # Ensure data is not None
            if data is None:
                print(f"Parsed data is None for {chain.name} address {address}")
                return Decimal(0)
            
            total_amount = Decimal(0)
            
            # Process rewards based on chain-specific data structure
            if chain.name == 'ATOM':
                total_data = data.get("total")
                if total_data and isinstance(total_data, list):
                    for reward in total_data:
                        if isinstance(reward, str) and reward.endswith('uatom'):
                            amount_str = reward.rstrip('uatom')
                            try:
                                total_amount = Decimal(amount_str)
                                break
                            except (ValueError, TypeError):
                                print(f"Error parsing ATOM amount: {amount_str}")
            elif chain.name == 'TIA':
                total_data = data.get("total")
                if total_data and isinstance(total_data, list):
                    for reward in total_data:
                        if isinstance(reward, dict) and reward.get("denom") == "utia":
                            total_amount += Decimal(reward["amount"])
                
                if total_amount == 0:
                    rewards_data = data.get("rewards")
                    if rewards_data and isinstance(rewards_data, list):
                        for validator_reward in rewards_data:
                            if isinstance(validator_reward, dict):
                                reward_list = validator_reward.get("reward")
                                if reward_list and isinstance(reward_list, list):
                                    for reward in reward_list:
                                        if isinstance(reward, dict) and reward.get("denom") == "utia":
                                            total_amount += Decimal(reward["amount"])
            elif chain.name == 'SAGA':
                total_data = data.get("total")
                if total_data and isinstance(total_data, list):
                    for reward in total_data:
                        if isinstance(reward, dict) and reward.get("denom") == "usaga":
                            total_amount += Decimal(reward["amount"])
                
                if total_amount == 0:
                    rewards_data = data.get("rewards")
                    if rewards_data and isinstance(rewards_data, list):
                        for validator_reward in rewards_data:
                            if isinstance(validator_reward, dict):
                                reward_list = validator_reward.get("reward")
                                if reward_list and isinstance(reward_list, list):
                                    for reward in reward_list:
                                        if isinstance(reward, dict) and reward.get("denom") == "usaga":
                                            total_amount += Decimal(reward["amount"])
            else:
                # Generic processing for other chains
                rewards_data = data.get("rewards")
                if rewards_data and isinstance(rewards_data, list):
                    for reward in rewards_data:
                        if isinstance(reward, dict):
                            reward_list = reward.get("reward")
                            if reward_list and isinstance(reward_list, list):
                                for amount in reward_list:
                                    if isinstance(amount, dict) and amount.get("amount"):
                                        total_amount += Decimal(amount["amount"])
                    
            return total_amount / Decimal(chain.denom_factor)
        except Exception as e:
            print(f"Unexpected error getting rewards for {chain.name} address {address}: {e}")
            return Decimal(0)

    def _check_command_exists(self, command: str) -> bool:
        """Check if a CLI command exists in PATH."""
        try:
            subprocess.run([command, "--version"], 
                         capture_output=True, 
                         text=True, 
                         check=False)
            return True
        except FileNotFoundError:
            return False

    def process_chain_rewards(self, chain: ChainConfig) -> tuple[List[Reward], Decimal]:
        """Process rewards for a chain."""
        price = self.get_price(chain)
        if price is None:
            print(f"Could not fetch {chain.name} price. Skipping chain.")
            return [], Decimal(0)

        significant_rewards = []
        total_usdc = Decimal(0)

        for address, identifier in chain.addresses.items():
            rewards = self.get_staking_rewards(chain, address)
            rewards_usdc = rewards * price

            total_usdc += rewards_usdc

            if rewards_usdc >= self.THRESHOLDS[chain.name]:
                significant_rewards.append(Reward(
                    identifier=identifier,
                    chain=chain.name,
                    amount=rewards,
                    usdc_value=rewards_usdc
                ))

        return significant_rewards, total_usdc

def main():
    print("🌌 Cosmos Rewards Calculator")
    print("=" * 50)
    
    calculator = CosmosRewardsCalculator()
    
    # Get and display prices
    print("\n📊 Current Token Prices:")
    for chain_name, chain_config in calculator.chains.items():
        price = calculator.get_price(chain_config)
        if price is not None:
            print(f"  {chain_name}: ${price:.3f}")
        else:
            print(f"  {chain_name}: Price unavailable")
    print()

    print("🔄 Processing rewards...")
    
    # Process all rewards
    all_rewards = []
    chain_totals = {}
    
    for chain_name, chain_config in calculator.chains.items():
        rewards, total_usdc = calculator.process_chain_rewards(chain_config)
        all_rewards.extend(rewards)
        chain_totals[chain_name] = total_usdc
    
    # Sort rewards by USDC value descending
    all_rewards.sort(key=lambda x: x.usdc_value, reverse=True)
    
    # Display unified rewards table
    if all_rewards:
        print("\n💰 Significant Rewards (Above Threshold):")
        print("-" * 60)
        print(f"{'Description':<25} {'Chain':<6} {'USDC':>12}")
        print("-" * 60)
        for reward in all_rewards:
            print(f"{reward.identifier:<25} {reward.chain:<6} ${reward.usdc_value:>11.2f}")
        print("-" * 60)
    else:
        print("\n💡 No rewards above threshold found.")
    
    # Display totals
    total_all_chains = sum(chain_totals.values())
    print(f"\n📈 Total Portfolio Value: ${total_all_chains:.2f}")
    print("\nChain Breakdown:")
    for chain, total in chain_totals.items():
        print(f"  {chain}: ${total:.2f}")

if __name__ == "__main__":
    main()
