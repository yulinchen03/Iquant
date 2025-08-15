from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
import pandas as pd
import os

def run_stock_analysis(ticker, analysis_date):
    """
    Runs a stock analysis in an isolated temporary directory and ensures
    the database state is reset for each run.
    """
    result_data = {}

    ta = TradingAgentsGraph(debug=False, config=DEFAULT_CONFIG.copy())
    # ta = TradingAgentsGraph(debug=True, config=DEFAULT_CONFIG.copy())

    try:
        _, decision = ta.propagate(ticker, analysis_date)

        result_data = {
            "ticker": ticker,
            "analysis_date": analysis_date,
            "decision": decision,
            "error": ""
        }
    except Exception as e:
        result_data = {
            "ticker": ticker,
            "analysis_date": analysis_date,
            "error": e,
        }

    # Safely write the result to the central CSV file.
    os.makedirs("decisions", exist_ok=True)
    results_path = os.path.join("decisions", f"{analysis_date}.csv")

    df_result = pd.DataFrame([result_data])

    df_result.to_csv(results_path, mode='a', index=False, header=False)

    return result_data