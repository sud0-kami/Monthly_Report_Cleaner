import pandas as pd
import argparse
from pathlib import Path
import sys
import json
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.styles import Font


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


    unit_report = {"total_revenue": float(total_revenue),
                   "total_units": int(total_units),
                   "rows written": len(df_clean),
                   "rows skipped": empty_skipped,
                   "incorrect quantity": incorrect_quantity,
                   "incorrect price": incorrect_price}
    s1 = pd.Series(unit_report)
    df_unit_report = s1.reset_index()
    df_unit_report = df_unit_report.rename(columns={'index': 'Summary', 0: 'total'})
    s2= pd.Series(revenue_by_product)
    product_report_df = s2.reset_index()
    product_report_df = product_report_df.rename(columns={'index': 'product', 0: 'Revenue'})

    with pd.ExcelWriter('report/report.xlsx', engine='openpyxl') as writer:
        df_clean.to_excel(writer, sheet_name='Sales', index=False)
        df_unit_report.to_excel(writer, sheet_name='Summary', index=False)
        product_report_df.to_excel(writer, sheet_name='Report', index=False)
    wb = load_workbook('report.xlsx')

    for ws in wb.worksheets:
        for col in ws.columns:
            col_letter = col[0].column_letter
            max_length = 0
            for cell in col:
                if cell.value is not None:
                    cell_length = max(
                        len(line) for line in str(cell.value).split("\n")
                    )
                    if cell_length > max_length:
                        max_length = cell_length
            ws.column_dimensions[col_letter].width = max_length + 3

        column_to_align = ["B","C","D"]
        for c_l in column_to_align:
            for cell in ws[c_l]:
                cell.alignment = Alignment(horizontal="left")
        for cell in ws[1]:
            cell.font = Font(bold=True)
        if ws.title == "Sales":
            ws.freeze_panes = "A2"
        if ws.title == "Summary":
            for row in ws.iter_rows(min_row=2):
                col_a = row[0]
                col_b = row[1]
                if str(col_a.value).strip() == "total_revenue":
                    col_b.number_format = '₹#,##0.00'
                    ws.column_dimensions["B"].width = 10
        if ws.title == "Report":
            for cell in ws["B"][1:]:
                cell.number_format = '₹#,##0.00'

            last_row = ws.max_row
            total_row = last_row + 1
            left_align = Alignment(horizontal="left")

            label_cell = ws[f"A{total_row}"]
            label_cell.value = "Total"
            label_cell.font = Font(bold=True)
            label_cell.alignment = left_align

            sum_cell = ws[f"B{total_row}"]
            sum_cell.value = f"=SUM(B2:B{last_row})"
            sum_cell.font = Font(bold=True)
            sum_cell.number_format = '₹#,##0.00'
            sum_cell.alignment = left_align

            if (ws.column_dimensions["B"].width or 0) < 16:
                ws.column_dimensions["B"].width = 16
    wb.save("report.xlsx")
if __name__ == "__main__":
    main()