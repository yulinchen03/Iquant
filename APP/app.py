import pandas as pd
from flask import Flask, render_template, jsonify, request, send_from_directory, abort, Response
import datetime
import json
import os
import pytz
import subprocess
import re

# --- Alpaca API Integration (using modern alpaca-py library) ---
from alpaca.common.exceptions import APIError
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockLatestTradeRequest
from alpaca.data.timeframe import TimeFrame

# Load API keys from environment variables for security
API_KEY = os.getenv('APCA_API_KEY_ID')
SECRET_KEY = os.getenv('APCA_API_SECRET_KEY')

# Instantiate Trading and Data clients for paper trading
trading_client = TradingClient(API_KEY, SECRET_KEY, paper=True)
data_client = StockHistoricalDataClient(API_KEY, SECRET_KEY)

app = Flask(__name__)

# --- Configuration ---
# Define the base directory for trading plan PDFs.
PLANS_BASE_DIR = 'trading_plans'


def add_or_update_entry(dataframe, new_entry):
    """
    Adds a new entry to the DataFrame or updates it if the date exists.
    Returns the modified DataFrame.
    """
    dataframe['date'] = dataframe['date'].astype(str)
    if new_entry['date'] in dataframe['date'].values:
        index = dataframe[dataframe['date'] == new_entry['date']].index
        dataframe.loc[index, 'value'] = new_entry['value']
    else:
        new_row_df = pd.DataFrame([new_entry])
        dataframe = pd.concat([dataframe, new_row_df], ignore_index=True)
    return dataframe


# --- Helper function to convert Alpaca models to dicts ---
def model_to_dict(model):
    """Converts an Alpaca Pydantic model to a dictionary."""
    if model is None:
        return {}
    return model.model_dump()


# --- Flask Routes ---

@app.route('/')
def dashboard():
    """Render the main dashboard page."""
    return render_template('dashboard.html')


@app.route('/api/portfolio', methods=['GET'])
def get_portfolio():
    """Get portfolio status, current value, and historical data from Alpaca."""
    try:
        account_info = trading_client.get_account()
        account_status = account_info.status.value
        portfolio_value = float(account_info.portfolio_value)

        csv_path = 'trader/account_data.csv'
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)

        if os.path.exists(csv_path):
            portfolio_df = pd.read_csv(csv_path)
        else:
            portfolio_df = pd.DataFrame(columns=['date', 'value'])

        today = datetime.date.today()
        analysis_date = f"{today.month}/{today.day}/{str(today.year)[-2:]}"
        new_entry = {"date": analysis_date, "value": portfolio_value}

        portfolio_df = add_or_update_entry(portfolio_df, new_entry)
        portfolio_df.to_csv(csv_path, index=False)

        historical_data = portfolio_df.tail(30).to_dict(orient='records')

        return jsonify({
            "status": account_status,
            "portfolio_value": portfolio_value,
            "historical_data": historical_data
        })
    except APIError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500


@app.route('/api/benchmark-history')
def get_benchmark_history():
    """
    Get historical data for a benchmark (e.g., SPY) and forward-fill for non-trading days.
    """
    symbol = request.args.get('symbol', 'SPY')
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    initial_value = float(request.args.get('initial_value', 10000))

    if not all([start_date_str, end_date_str]):
        return jsonify({"error": "start_date and end_date parameters are required"}), 400

    try:
        start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
        end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d")

        bars_request = StockBarsRequest(
            symbol_or_symbols=[symbol],
            timeframe=TimeFrame.Day,
            start=start_date,
        )

        bars = data_client.get_stock_bars(bars_request).df

        if isinstance(bars.index, pd.MultiIndex):
            bars = bars.loc[symbol]

        if bars.empty:
            lookback_end = start_date - datetime.timedelta(days=1)
            lookback_start = lookback_end - datetime.timedelta(days=10)

            last_price_request = StockBarsRequest(
                symbol_or_symbols=[symbol],
                timeframe=TimeFrame.Day,
                start=lookback_start,
                end=lookback_end
            )
            last_bars = data_client.get_stock_bars(last_price_request).df

            if isinstance(last_bars.index, pd.MultiIndex):
                last_bars = last_bars.loc[symbol]

            if not last_bars.empty:
                last_known_price_df = last_bars.iloc[-1:].copy()
                last_known_price_df.index = [start_date]
                bars = last_known_price_df

        # **FIX:** Normalize the index to remove timezone info and prevent reindex issues.
        bars.index = bars.index.normalize().tz_localize(None)

        full_date_range = pd.date_range(start=start_date, end=end_date, freq='D')

        bars = bars.reindex(full_date_range).ffill()

        if bars.dropna().empty:
            return jsonify({"error": f"Could not find any historical data for {symbol} to create a benchmark."}), 404

        first_valid_price = bars['close'].dropna().iloc[0]
        shares = initial_value / first_valid_price

        benchmark_history = []
        for index, row in bars.iterrows():
            if not pd.isna(row['close']):
                benchmark_history.append({
                    "date": index.strftime("%Y-%m-%d"),
                    "value": row['close'] * shares
                })

        return jsonify(benchmark_history)

    except Exception as e:
        return jsonify({"error": f"An error occurred while fetching benchmark data: {e}"}), 500


@app.route('/api/holdings', methods=['GET'])
def get_holdings():
    """Get current portfolio holdings from Alpaca."""
    try:
        positions = trading_client.get_all_positions()
        holdings_data = [model_to_dict(p) for p in positions]
        return jsonify(holdings_data)
    except APIError as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/analysis', methods=['GET'])
def run_analysis():
    """
    Run portfolio analysis script and stream progress to the client.
    """

    def generate():
        try:
            # Command to execute your screener script
            command = ["python", "-m", "screener.run"]

            # Start the subprocess
            # We redirect stderr to stdout to capture tqdm output
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )

            # Regular expression to extract percentage from tqdm output
            progress_regex = re.compile(r"(\d+)%")

            # Read the output line by line and stream it
            for line in iter(process.stdout.readline, ''):
                print(line)
                # Search for percentage in the line
                match = progress_regex.search(line)
                if match:
                    progress = int(match.group(1))
                    # Send progress data as a Server-Sent Event (SSE)
                    yield f"data: {json.dumps({'progress': progress, 'line': line.strip()})}\n\n"
                else:
                    # Send other lines as logs
                    yield f"data: {json.dumps({'log': line.strip()})}\n\n"

            process.stdout.close()
            return_code = process.wait()

            if return_code == 0:
                yield f"data: {json.dumps({'status': 'success', 'message': 'Analysis completed successfully.'})}\n\n"
            else:
                yield f"data: {json.dumps({'status': 'error', 'message': f'Analysis failed with return code {return_code}'})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'status': 'error', 'message': str(e)})}\n\n"

    # Return a streaming response
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/plans', methods=['GET'])
def get_trading_plans():
    """Get a list of available trading plan PDF files for a specific date."""
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({"error": "Date parameter is required"}), 400
    try:
        date_dir = os.path.join(PLANS_BASE_DIR, date_str)
        if not os.path.isdir(date_dir):
            return jsonify({"error": f"No plans found for date: {date_str}"}), 404
        pdf_files = [f for f in os.listdir(date_dir) if f.lower().endswith('.pdf')]
        return jsonify({"date": date_str, "plans": pdf_files, "count": len(pdf_files)})
    except Exception as e:
        return jsonify({"error": "An internal server error occurred"}), 500


@app.route('/api/plans/<string:date>/<string:filename>', methods=['GET'])
def get_specific_plan_file(date, filename):
    """Serves a specific PDF file from the directory corresponding to the date."""
    try:
        date_dir = os.path.join('..', PLANS_BASE_DIR, date)
        return send_from_directory(date_dir, filename)
    except FileNotFoundError:
        abort(404, description=f"File '{filename}' not found for date '{date}'")
    except Exception as e:
        abort(500, description="An internal server error occurred")


# --- NEW ALPACA API ENDPOINTS ---

@app.route('/api/alpaca/account')
def get_alpaca_account_info():
    """Return account data from Alpaca API."""
    try:
        account = trading_client.get_account()
        return jsonify(model_to_dict(account))
    except APIError as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/alpaca/market-status')
def get_market_status():
    """Return market open/closed status in Amsterdam time."""
    try:
        clock = trading_client.get_clock()
        amsterdam_tz = pytz.timezone('Europe/Amsterdam')

        def format_time(dt):
            if dt.tzinfo is None:
                dt = pytz.utc.localize(dt)
            return dt.astimezone(amsterdam_tz).strftime('%Y-%m-%d %H:%M %Z')

        return jsonify({
            "is_open": clock.is_open,
            "next_open": format_time(clock.next_open),
            "next_close": format_time(clock.next_close),
            "timestamp": format_time(clock.timestamp)
        })
    except APIError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500


@app.route('/api/alpaca/quote/<symbol>')
def get_stock_quote(symbol):
    """Return the latest trade price for a stock (compatible with free data plan)."""
    try:
        request_params = StockLatestTradeRequest(symbol_or_symbols=symbol)
        latest_trade = data_client.get_stock_latest_trade(request_params)

        trade_data = latest_trade.get(symbol)
        if not trade_data:
            return jsonify({"error": f"No trade data found for {symbol}"}), 404

        return jsonify(model_to_dict(trade_data))
    except APIError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500


@app.route('/api/alpaca/orders', methods=['POST'])
def place_order():
    """Submit order to Alpaca."""
    from alpaca.trading.enums import OrderSide, TimeInForce
    try:
        order_data = request.get_json()
        if not order_data:
            return jsonify({"error": "Request body cannot be empty"}), 400

        market_order_data = MarketOrderRequest(
            symbol=order_data['symbol'],
            qty=order_data['qty'],
            side=OrderSide(order_data['side']),
            time_in_force=TimeInForce(order_data.get('time_in_force', 'day'))
        )
        order = trading_client.submit_order(order_data=market_order_data)
        return jsonify(model_to_dict(order)), 201
    except APIError as e:
        return jsonify({"error": str(e)}), 400
    except (KeyError, ValueError) as e:
        return jsonify({"error": f"Invalid or missing field: {e}"}), 400
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500


@app.route('/api/alpaca/orders', methods=['GET'])
def get_orders():
    """Return recent orders."""
    from alpaca.trading.enums import QueryOrderStatus
    try:
        request_params = GetOrdersRequest(
            status=QueryOrderStatus.ALL,
            limit=50,
            nested=True
        )
        orders = trading_client.get_orders(filter=request_params)
        return jsonify([model_to_dict(o) for o in orders])
    except APIError as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/alpaca/positions', methods=['GET'])
def get_positions():
    """Return current positions."""
    try:
        positions = trading_client.get_all_positions()
        return jsonify([model_to_dict(p) for p in positions])
    except APIError as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Make sure to set debug=False in a production environment
    app.run(debug=True, port=5001)
