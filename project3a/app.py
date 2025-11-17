from flask import Flask, render_template, request
import requests
from datetime import datetime
import matplotlib
matplotlib.use("Agg")  
import matplotlib.pyplot as plt
import io
import base64
import csv

app = Flask(__name__)

API_KEY = "G6S32AHULPHG2KS5"


#load stock symbols from stocks.csv
def load_symbols(path="stocks.csv"):
    symbols = []
    try:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                sym = row.get("Symbol") or row.get("symbol")
                if sym:
                    symbols.append(sym.strip())
    except Exception as e:
        print("Error loading stocks.csv:", e)

    if not symbols:
        symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
    return sorted(set(symbols))


SYMBOLS = load_symbols()


def fetch_filtered_data(symbol, function, begin_date, end_date):
    url = (
        f"https://www.alphavantage.co/query?"
        f"function={function}&symbol={symbol}&apikey={API_KEY}"
    )
    response = requests.get(url)
    data = response.json()

    key_name = next((k for k in data.keys() if "Time Series" in k), None)
    if not key_name:
        raise RuntimeError("Could not find time series data.")

    time_series = data[key_name]
    dates = []
    closing_prices = []

    for date_str, daily_data in time_series.items():
        if begin_date <= date_str <= end_date:
            dates.append(datetime.strptime(date_str, "%Y-%m-%d"))
            closing_prices.append(float(daily_data["4. close"]))

    if not dates:
        raise RuntimeError("No data found for the given date range.")

    dates, closing_prices = zip(*sorted(zip(dates, closing_prices)))
    return dates, closing_prices


def create_chart(dates, prices, chart_type, title):
    plt.figure(figsize=(10, 6))

    if chart_type.lower() == "bar":
        plt.bar(dates, prices, label="Closing Price")
    else:
        plt.plot(dates, prices, marker="o", linestyle="-", label="Closing Price")

    plt.title(title)
    plt.xlabel("Date")
    plt.ylabel("Closing Price (USD)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close()

    img_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return img_base64


@app.route("/", methods=["GET", "POST"])
def index():
    chart_image = None
    error = None

    selected_symbol = ""
    chart_type = "line"
    function = "TIME_SERIES_DAILY"
    begin_date = ""
    end_date = ""

    if request.method == "POST":
        selected_symbol = request.form.get("symbol", "").strip()
        chart_type = request.form.get("chart_type", "line")
        function = request.form.get("function", "TIME_SERIES_DAILY")
        begin_date = request.form.get("begin_date", "").strip()
        end_date = request.form.get("end_date", "").strip()

        try:
            if not selected_symbol:
                raise ValueError("Please select a stock symbol.")

            #validate dates
            datetime.strptime(begin_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")
            if end_date < begin_date:
                raise ValueError("End date cannot be before the beginning date.")

            dates, prices = fetch_filtered_data(
                selected_symbol, function, begin_date, end_date
            )

            title = (
                f"{selected_symbol.upper()} Closing Prices "
                f"({function}) from {begin_date} to {end_date}"
            )
            chart_image = create_chart(dates, prices, chart_type, title)

        except Exception as e:
            error = str(e)

    return render_template(
        "index.html",
        symbols=SYMBOLS,
        chart_image=chart_image,
        error=error,
        selected_symbol=selected_symbol,
        chart_type=chart_type,
        function=function,
        begin_date=begin_date,
        end_date=end_date,
    )



