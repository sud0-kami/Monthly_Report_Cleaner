# Monthly Sales Report (pandas)

Reads messy daily sales CSV files, cleans them, and produces a CSV, a JSON summary and an Excel report.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main_py/main.py pd_sales_data
```

The argument is the folder that contains the sales CSV files.

## Input

CSV files with these columns: `product, quantity, price, customer_phone`

## What it does

- Combines all the CSV files in the folder
- Cleans product names and converts quantity and price to numbers
- Treats empty rows and invalid quantity or price (text, zero, negative) as skipped or incorrect
- Calculates total revenue, total units and revenue per product

## Output

The `report/` folder is created automatically.

- `report/cleaned.csv`: the cleaned rows
- `report/report.json`: total revenue, total units, revenue by product
- `report/sales_report.xlsx`: Excel report with three sheets
  - **Summary**: totals, rows written, rows skipped, incorrect quantity and price counts
  - **Revenue by Product**: revenue per product with a `=SUM` total row
  - **Cleaned Data**: all cleaned rows, header row frozen

## Example result

```
Total revenue: 4997.0
Total units: 92
Rows written: 38
```