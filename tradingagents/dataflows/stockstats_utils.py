import pandas as pd
import yfinance as yf
from stockstats import wrap, StockDataFrame
from typing import Annotated
import os
from .config import get_config


class StockstatsUtils:
    @staticmethod
    def get_stock_stats(
            symbol: Annotated[str, "ticker symbol for the company"],
            indicator: Annotated[
                str, "quantitative indicators based off of the stock data for the company"
            ],
            curr_date: Annotated[
                str, "curr date for retrieving stock price data, YYYY-mm-dd"
            ],
            data_dir: Annotated[
                str,
                "directory where the stock data is stored.",
            ],
            online: Annotated[
                bool,
                "whether to use online tools to fetch data or offline tools. If True, will use online tools.",
            ] = False,
    ):
        """
        Retrieves a specific technical indicator value for a stock on a given date.
        """
        data = None

        try:
            if not online:
                # Offline mode: Load data from a local CSV file.
                file_path = os.path.join(
                    data_dir,
                    f"{symbol}-YFin-data-2015-01-01-2025-03-25.csv",
                )
                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"Offline data file not found: {file_path}")
                data = pd.read_csv(file_path)
            else:
                # Online mode: Fetch data from Yahoo Finance.
                config = get_config()
                cache_dir = config["data_cache_dir"]
                os.makedirs(cache_dir, exist_ok=True)

                # Use a consistent date format for file naming
                end_date = pd.Timestamp.today().strftime("%Y-%m-%d")
                start_date = (pd.Timestamp.today() - pd.DateOffset(years=15)).strftime("%Y-%m-%d")

                data_file = os.path.join(
                    cache_dir,
                    f"{symbol}-YFin-data-{start_date}-{end_date}.csv",
                )

                data = yf.download(
                    symbol,
                    start=start_date,
                    end=end_date,
                    progress=False,
                    auto_adjust=True,
                )

                data = data.reset_index()
                data.to_csv(data_file, index=False)

            if data is None or data.empty:
                return f"No data could be loaded for {symbol}."

            # **FIX:** Standardize the DataFrame to meet stockstats requirements.
            # 1. Ensure all column names are lowercase.
            data.columns = [col.lower() for col in data.columns]

            # 2. Ensure the 'date' column is in datetime format and set as the index.
            if 'date' not in data.columns:
                return "DataFrame must contain a 'date' column."

            data['date'] = pd.to_datetime(data['date'])
            data.set_index('date', inplace=True)

            # 3. **FIX:** Explicitly convert financial columns to numeric types.
            # This prevents the "No numeric types to aggregate" error.
            for col in ['open', 'high', 'low', 'close', 'volume']:
                if col in data.columns:
                    data[col] = pd.to_numeric(data[col], errors='coerce')

            # Drop rows with NaN values that might have been created during coercion
            data.dropna(subset=['open', 'high', 'low', 'close', 'volume'], inplace=True)

            # 4. Use StockDataFrame for calculations.
            stock_stat_df = StockDataFrame.retype(data)

            # 5. Calculate the indicator and get the value for the specific date.
            indicator_lower = indicator.lower()
            # Accessing the column triggers the calculation.
            _ = stock_stat_df[indicator_lower]

            # Convert curr_date to timestamp for precise matching
            target_date = pd.to_datetime(curr_date)

            if target_date in stock_stat_df.index:
                indicator_value = stock_stat_df.loc[target_date, indicator_lower]
                return indicator_value
            else:
                # If the exact date is not a trading day, find the closest previous day.
                # 'asof' finds the last row at or before the given date.
                closest_data = stock_stat_df.asof(target_date)
                if closest_data is not None and pd.notna(closest_data[indicator_lower]):
                    return closest_data[indicator_lower]
                else:
                    return "N/A: Not a trading day and no prior data available."

        except FileNotFoundError as e:
            return f"Stockstats failed: {e}"
        except KeyError:
            return f"Indicator '{indicator}' not found or could not be calculated for {symbol}."
        except Exception as e:
            return f"An unexpected error occurred in get_stock_stats for {symbol}: {e}"

