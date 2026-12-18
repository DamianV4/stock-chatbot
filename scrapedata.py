"""Scrape stock data for the chatbot.

This file follows the professor's bot examples (TMDB movie/TV and
SoundCharts): Function 1 searches for what the user asked about, and
Function 2 collects the results into a dictionary for the chatbot.
Our data comes from the local metrics CSV file (daily closing prices
from Google Finance, January 1 - December 17, 2026), so no API key
is needed.
"""

import os

import pandas

METRICS_FILE = os.path.join(os.path.dirname(__file__), "stock_metrics_2026.csv")

# Company names and tickers the chatbot accepts
COMPANIES = {
    "nvidia": "NVIDIA",
    "nvda": "NVIDIA",
    "apple": "Apple",
    "aapl": "Apple",
    "microsoft": "Microsoft",
    "msft": "Microsoft",
    "meta": "Meta",
    "meta platforms": "Meta",
    "facebook": "Meta",
}

ANTHROPIC_KEYS = {"anthropic", "claude"}


# Function 1: Search for a company
def search_company(company_name):
    # Look up the company name or ticker in the metrics file
    key = company_name.strip().lower()

    if key in ANTHROPIC_KEYS:
        # Anthropic is a private company, so it has no stock row
        return [{"Company": "Anthropic"}]

    if key in COMPANIES:
        name = COMPANIES[key]
        results = pandas.read_csv(METRICS_FILE)
        row = results[results["Company"] == name]
        if not row.empty:
            return [row.iloc[0].to_dict()]

    return []


# Function 2: Display the results
def display_results(results):
    if results:
        # I create an empty dictionary here to store my scraped data
        output = {"Company": [], "Ticker": [], "BeginningPrice": [],
                  "EndingPrice": [], "YearSimpleReturn": [],
                  "AnnualizedVolatility": []}

        # Get the first matching company
        company = results[0]

        # company is a dictionary
        output["Company"].append(company["Company"])

        if company["Company"] == "Anthropic":
            # Private company, no stock data to add
            return output

        output["Ticker"].append(company["Ticker"])
        output["BeginningPrice"].append(company["BeginningPrice"])
        output["EndingPrice"].append(company["EndingPrice"])
        output["YearSimpleReturn"].append(company["YearSimpleReturn"])
        # The CSV column is named AnnualizedVolatility_DailyReturns
        output["AnnualizedVolatility"].append(
            company["AnnualizedVolatility_DailyReturns"]
        )

        return output
    else:
        return "Company not found"


# These are for testing just to make sure I did not make any function set up error
# company_name = "NVIDIA"
# results = search_company(company_name)
# Call function 2
# display_results = display_results(results)
