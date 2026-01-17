"""Temporary script to check Excel columns"""
import sys
import os

try:
    import pandas as pd
except ImportError:
    os.system("pip install pandas openpyxl")
    import pandas as pd

excel_path = "../Loan Details.xlsx"
if os.path.exists(excel_path):
    df = pd.read_excel(excel_path)
    print("=" * 50)
    print(f"Excel File: {excel_path}")
    print(f"Total Rows: {len(df)}")
    print(f"\nColumns Found:")
    for i, col in enumerate(df.columns, 1):
        print(f"{i}. {col}")
    print("\nFirst Row Sample Data:")
    print(df.iloc[0].to_dict())
    print("=" * 50)
else:
    print(f"File not found at: {excel_path}")
