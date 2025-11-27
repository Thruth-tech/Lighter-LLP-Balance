# Lighter LLP Position Tracker

Track your Lighter.xyz Liquidity Pool (LLP) positions in real-time from the command line.

## What it does

Fetches your current LLP vault position including:

- Current share price (calculated from live TVL)
- Your position value
- Profit/Loss and ROI percentage
- Pool stats (TVL, APY, ownership percentage)

## Requirements

Python 3.7+ with these packages:

```bash
pip install websockets aiohttp
```

## Setup

1. Find your account index:

   - Go to https://apidocs.lighter.xyz/reference/accountsbyl1address
   - Query your account index by pasting your lighter address on l1_address
   - Press "try it" and copy your account index below eg."index": 24410

2. Edit the script:
   ```python
   ACCOUNT_INDEX = 00000  # Replace with your account index
   ```

## Usage

```bash
python lighter.py
```

## Example Output

```
============================================================
LIGHTER LLP POSITION TRACKER
============================================================

Pool Index: 281474976710654
Shares Owned: 48,597,020

============================================================
POOL STATS
============================================================
TVL (Total Value Locked): $500,506,184.14
Share Price:              $0.003305
APY:                      12.50%
Your Pool Ownership:      0.0097%

============================================================
YOUR POSITION
============================================================
Entry Value:    $159,968.20
Current Value:  $160,590.94
------------------------------------------------------------
PROFIT: $622.74 (+0.39%)
============================================================
```

## How it works

- Connects to Lighter's WebSocket API (no authentication needed)
- Fetches your shares from the account channel
- Queries pool data via REST API
- Calculates real-time share price from current TVL
- Displays your position value and performance
