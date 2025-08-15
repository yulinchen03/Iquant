import datetime
import json
import os
from pathlib import Path

import markdown2
import pandas as pd
from weasyprint import HTML

EVAL_DIR = Path('eval_results')
OUTPUT_DIR = Path('trading_plans')

def extract_plan(ticker, analysis_date, decision):
    os.makedirs(EVAL_DIR, exist_ok=True)
    file_path = EVAL_DIR / analysis_date / ticker / 'TradingAgentsStrategy_logs' / 'full_states_log.json'
    title = 'final_trade_decision'

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        date_data = data.get(analysis_date)

        if date_data:
            value = date_data.get(title)

            if value is not None:
                save_plan(value, ticker, analysis_date, decision)
            else:
                print(f"The key {title} was not found for the date {analysis_date}.")
        else:
            print(f"The date {analysis_date} was not found in the file.")

    except FileNotFoundError:
        print(f"Error: The file at '{file_path}' was not found.")
    except json.JSONDecodeError:
        print(f"Error: The file at '{file_path}' is not a valid JSON file.")

def save_plan(plan, ticker, analysis_date, decision):
    os.makedirs(OUTPUT_DIR / analysis_date, exist_ok=True)
    output_path = OUTPUT_DIR / analysis_date / f"{ticker}({decision}).pdf"

    html_string = markdown2.markdown(
        plan, extras=["fenced-code-blocks", "tables"]
    )

    try:
        HTML(string=html_string).write_pdf(output_path)
        print(f"✅ Successfully saved report to: {output_path}")
    except Exception as e:
        print(f"❌ An error occurred during PDF creation: {e}")


if __name__ == '__main__':
    analysis_date = datetime.date.today().strftime("%Y-%m-%d")

    decisions_path = f'decisions/{analysis_date}.csv'
    holdings_path = f'holdings/holdings.csv'

    try:
        decisions_df = pd.read_csv(decisions_path, header=None, names=['ticker', 'date', 'decision'])
        holdings_df = pd.read_csv(holdings_path, header=None, names=['ticker', 'purchase_date', 'quantity', 'cost'])

        # 2. Filter the decisions DataFrame directly.
        #    This creates a new DataFrame containing only the rows we care about.
        actions_to_take = decisions_df[decisions_df['decision'].isin(['BUY', 'SELL'])]

        # 3. Iterate over the filtered DataFrame and call the function.
        print("Processing decision...")
        for index, row in actions_to_take.iterrows():
            if row['decision'] == 'BUY' or (row['decision'] == 'SELL' and row['ticker'] in holdings_df['ticker']):
                extract_plan(row['ticker'], analysis_date)

    except FileNotFoundError as e:
        print(f"Error: A required file was not found. Details: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")