import pandas as pd
import argparse
from pathlib import Path
import sys
import json
import numpy as np


def main():
    parser = argparse.ArgumentParser(
        description="""Reads a folder of daily sales CSV files, 
        cleans the rows, and writes a cleaned CSV plus a JSON 
        summary of revenue. 
        """
    )
    parser.add_argument("folder",help="Path to folder containing sales_*.csv files")
    args = parser.parse_args()
    folder = Path(args.folder)

    dfs=[]

    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        sys.exit(1)
    else:
        dir = sorted(folder.glob("sales_*.csv"))
        if not dir:
            print(f"No files found: {folder}")
            sys.exit(1)
    for file in dir:
        file_path = Path(file)
        date = file.stem.replace("sales_", "")

        temp_df = pd.read_csv(file_path,skip_blank_lines=False)
        temp_df['date'] = date

        cols = ["date"] + [c for c in temp_df.columns if c != "date"]
        temp_df = temp_df[cols]

        dfs.append(temp_df)
    df = pd.concat(dfs, ignore_index=True)

    df['product'] = df['product'].str.strip().str.title()
    s = pd.to_numeric(df['quantity'], errors='coerce').astype('Int64')
    df['quantity'] = s.mask(s <= 0)
    s = pd.to_numeric(df['price'], errors='coerce')
    df['price'] = s.mask(s <= 0)

    df["customer_phone"] = (df["customer_phone"]
                    .fillna(np.nan)
                    .astype(str).str.replace(r"\D","",regex=True)
                    .str[-10:])

    invalid = (
            df["quantity"].isna() | (df["quantity"] <= 0) |
            df["price"].isna() | (df["price"] <= 0)
    )

    df_clean = df.loc[~invalid].reset_index(drop=True)

    total_units = df_clean["quantity"].sum()
    total_revenue = (df_clean["quantity"] * df_clean["price"]).sum()
    data_cols = [c for c in df.columns if c != "date"]
    empty_skipped =int(df[data_cols].replace(["", "N/A", "null"], pd.NA).isna().all(axis=1).sum())

    print(f"Files read: {len(dir)}")
    print(f"Rows read: {len(df)}")

    df[data_cols] = (
        df[data_cols]
        .replace(["", "N/A", "n/a", "null", "None", "NULL", "NONE"], pd.NA)
        .replace(r"^\s*$", pd.NA, regex=True)
    )
    df = df.dropna(subset=data_cols, how="all")

    incorrect_quantity = int(df['quantity'].isna().sum())
    incorrect_price = int(df['price'].isna().sum())
    revenue_by_product = ((df_clean.groupby('product')['quantity'].sum()) *(df_clean.groupby('product')['price'].first())).sort_values(ascending=False).to_dict()



    print(f"Rows written: {len(df_clean)}")
    print(f"Empty rows skipped: {empty_skipped}")
    print(f"Total revenue: {total_revenue}")
    print(f"Total units: {total_units}")
    print(f"Incorrect Quantity: {incorrect_quantity}")
    print(f"Incorrect Price: {incorrect_price}")
    print(f"Revenue by product: {revenue_by_product}")

    Path("report").mkdir(exist_ok=True)
    df_clean.to_csv("report/cleaned.csv", index=False)
    report = {"total_revenue": float(total_revenue),
              "total_units": int(total_units),
              "revenue_by_product": revenue_by_product}
    with open("report/report.json", "w") as f:
        json.dump(report, f,indent=2)
if __name__ == "__main__":
    main()