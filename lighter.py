import asyncio
import websockets
import json
import aiohttp

WEBSOCKET_URL = "wss://mainnet.zklighter.elliot.ai/stream"
API_BASE_URL = "https://mainnet.zklighter.elliot.ai/api/v1"

# SET YOUR ACCOUNT INDEX HERE
ACCOUNT_INDEX = 00000  # <-- e.g. 12345


async def fetch_pool_data(pool_index):
    """Fetch pool account data including share price, TVL, and other metrics."""
    url = f"{API_BASE_URL}/account?by=index&value={pool_index}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    accounts = data.get("accounts", [])

                    if len(accounts) > 0:
                        pool_account = accounts[0]
                        pool_info = pool_account.get("pool_info", {})

                        # Extract pool data
                        tvl = float(pool_account.get("total_asset_value", 0))
                        total_shares = pool_info.get("total_shares", 0) if pool_info else 0
                        apy = pool_info.get("annual_percentage_yield", 0) if pool_info else 0

                        # Calculate REAL-TIME share price from current TVL
                        # This matches what the frontend does and gives live updates
                        share_price = None
                        if tvl and total_shares > 0:
                            share_price = tvl / total_shares

                        return {
                            "share_price": share_price,
                            "tvl": tvl,
                            "total_shares": total_shares,
                            "apy": apy
                        }

                    return None
                else:
                    return None

    except Exception as e:
        print(f"ERROR fetching pool data: {e}")
        return None


async def get_llp_position():
    """Fetch LLP position using only account index (no auth needed)."""
    
    if ACCOUNT_INDEX is None:
        print("ERROR: Set your ACCOUNT_INDEX at the top of the script")
        return
    
    print(f">> Connecting to Lighter...")

    async with websockets.connect(WEBSOCKET_URL) as ws:
        print(f">> Connected! Fetching account {ACCOUNT_INDEX}...")
        
        # account_all channel - NO AUTH REQUIRED
        await ws.send(json.dumps({
            "type": "subscribe",
            "channel": f"account_all/{ACCOUNT_INDEX}"
        }))
        
        while True:
            try:
                response = await asyncio.wait_for(ws.recv(), timeout=10.0)
                data = json.loads(response)
                
                if "account_all" in data.get("channel", ""):
                    shares = data.get("shares", [])

                    print(f"\n{'='*60}")
                    print(f"LIGHTER LLP POSITION TRACKER")
                    print(f"{'='*60}")

                    if shares:
                        for share in shares:
                            pool_index = share.get("public_pool_index")
                            shares_amount = int(share.get("shares_amount", 0))
                            entry_usdc = float(share.get("entry_usdc", "0"))

                            print(f"\nPool Index: {pool_index}")
                            print(f"Shares Owned: {shares_amount:,}")

                            # Fetch pool data including share price and TVL
                            pool_data = await fetch_pool_data(pool_index)

                            if pool_data and pool_data["share_price"]:
                                share_price = pool_data["share_price"]
                                tvl = pool_data["tvl"]
                                total_shares = pool_data["total_shares"]
                                apy = pool_data["apy"]

                                # Calculate current value and pool ownership
                                current_value = shares_amount * share_price
                                profit_loss = current_value - entry_usdc
                                roi_percentage = (profit_loss / entry_usdc * 100) if entry_usdc > 0 else 0
                                pool_ownership = (shares_amount / total_shares * 100) if total_shares > 0 else 0

                                print(f"\n{'='*60}")
                                print(f"POOL STATS")
                                print(f"{'='*60}")
                                print(f"TVL (Total Value Locked): ${tvl:,.2f}")
                                print(f"Share Price:              ${share_price:.6f}")
                                print(f"APY:                      {apy:.2f}%")
                                print(f"Your Pool Ownership:      {pool_ownership:.4f}%")

                                print(f"\n{'='*60}")
                                print(f"YOUR POSITION")
                                print(f"{'='*60}")
                                print(f"Entry Value:    ${entry_usdc:,.2f}")
                                print(f"Current Value:  ${current_value:,.2f}")
                                print(f"{'-'*60}")

                                # Show profit/loss
                                pl_symbol = "PROFIT" if profit_loss >= 0 else "LOSS"
                                print(f"{pl_symbol}: ${abs(profit_loss):,.2f} ({roi_percentage:+.2f}%)")

                            else:
                                print(f"\nCould not fetch pool data")
                                print(f"Entry Value: ${entry_usdc:,.2f}")

                            print(f"{'='*60}")

                    else:
                        print("\nNo LLP positions found")
                        print(f"{'='*60}")

                    break
                    
                elif data.get("type") == "error":
                    print(f"ERROR: {data}")
                    break

            except asyncio.TimeoutError:
                print("TIMEOUT: Check your account index")
                break


if __name__ == "__main__":
    asyncio.run(get_llp_position())
