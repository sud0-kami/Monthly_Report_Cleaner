# Monthly Sales Report (pandas)

Reads a folder of daily sales CSV files, cleans the rows, and writes a cleaned CSV plus a JSON summary of revenue.

## Setup

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run it from the project folder:

```
python main_py/main.py pd_sales_data
```

The folder you pass in must contain files named `sales_YYYY-MM-DD.csv` with these columns:

`product, quantity, price, customer_phone`

## What it does

- Reads every `sales_*.csv` file and adds a `date` column taken from the file name
- Cleans product names (extra spaces removed, Title Case)
- Keeps only the last 10 digits of the phone number
- Skips rows that are empty, or where quantity or price is missing, not a number, or 0 or less
- Prints a summary of rows read, written and skipped

## Output

Written to the `report/` folder, which the program creates if it doesn't exist:

- `cleaned.csv`: the valid rows, with the date column
- `report.json`: `total_revenue`, `total_units` and `revenue_by_product` (highest first)

## Example (sample data)

```
Files read: 4
Rows read: 50
Rows written: 38
Empty rows skipped: 2
Total revenue: 4997.0
Total units: 92
Incorrect Quantity: 5
Incorrect Price: 5
```