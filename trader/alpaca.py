import alpaca_trade_api as tradeapi
import os

# Get API keys from environment variables
api_key = os.getenv('APCA_API_KEY_ID')
secret_key = os.getenv('APCA_API_SECRET_KEY')
# The paper trading URL
base_url = 'https://paper-api.alpaca.markets'

def get_account_info():
    # Check if keys are loaded
    if not api_key or not secret_key:
        print("Error: API keys not found in environment variables.")
        print("Please set APCA_API_KEY_ID and APCA_API_SECRET_KEY.")
    else:
        print("API keys loaded successfully.")

    # --- Authenticate with Alpaca ---
    try:
        api = tradeapi.REST(api_key, secret_key, base_url=base_url, api_version='v2')

        # Get our account information.
        account = api.get_account()

        # Print the current status of our account.
        print(f"\nAccount Status: {account.status}")
        print(f"Buying Power:   ${float(account.buying_power):,}")
        print(f"Portfolio Value:  ${float(account.portfolio_value):,}")
        return account.status, account.portfolio_value

    except Exception as e:
        print(f"\nAn error occurred while connecting to Alpaca: {e}")
        return "ERROR", 0.0

    # TODO Parse final trade decisions from 'BUY' AND 'SELL' REPORTS AND SUMMARIZE THE PLANS USING LLM
    # TODO Put it all in a collection
    # TODO Display it on an interface