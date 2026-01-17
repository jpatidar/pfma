"""
Script to load loans from Excel file into MongoDB
Run from project root: python load_loans.py
"""
import sys
import os
from pathlib import Path

# Install required packages if not available
try:
    import pandas as pd
except ImportError:
    print("Installing pandas and openpyxl...")
    os.system("pip install pandas openpyxl")
    import pandas as pd

try:
    from motor.motor_asyncio import AsyncIOMotorClient
    import asyncio
    from datetime import datetime
except ImportError:
    print("Error: motor library not found. This script should be run from the backend container or with all dependencies installed.")
    sys.exit(1)

async def load_loans():
    """Load loans from Excel file"""
    excel_path = Path(__file__).parent / "Loan Details.xlsx"
    
    if not excel_path.exists():
        print(f"Error: Excel file not found at {excel_path}")
        return
    
    print(f"Reading Excel file: {excel_path}")
    df = pd.read_excel(excel_path)
    
    print(f"\nFound {len(df)} rows")
    print(f"Columns: {df.columns.tolist()}\n")
    
    # MongoDB connection
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_uri)
    db = client.get_database("finance_app")
    collection = db.loans
    
    # Delete all existing loans
    print("Deleting existing loans...")
    result = await collection.delete_many({})
    print(f"Deleted {result.deleted_count} existing loans\n")
    
    # Prepare loans for insertion
    loans_to_insert = []
    
    for index, row in df.iterrows():
        loan = {}
        
        # Map columns (case-insensitive, flexible matching)
        column_mapping = {
            'principal': ['principal', 'amount', 'p'],
            'interest': ['interest', 'rate', 'i', '%'],
            'start_date': ['start_date', 'start date', 'start', 'loan start'],
            'end_date': ['end_date', 'end date', 'end', 'loan end'],
            'emi_date': ['emi_date', 'emi date', 'emi', 'due date', 'due'],
            'current_installment_number': ['current_installment', 'installment', 'inst', 'no', 'number'],
            'current_emi_date': ['current_emi_date', 'current emi date', 'current due'],
        }
        
        # Find matching columns
        df_cols_lower = {str(col).strip().lower(): col for col in df.columns}
        for field, possible_names in column_mapping.items():
            for name in possible_names:
                if name in df_cols_lower:
                    value = row[df_cols_lower[name]]
                    if pd.notna(value):
                        loan[field] = value
                    break
        
        # Handle date columns
        date_fields = ['start_date', 'end_date', 'current_emi_date']
        for field in date_fields:
            if field in loan:
                if isinstance(loan[field], pd.Timestamp):
                    loan[field] = loan[field].to_pydatetime()
                elif isinstance(loan[field], str):
                    try:
                        loan[field] = pd.to_datetime(loan[field]).to_pydatetime()
                    except:
                        if field != 'current_emi_date':
                            del loan[field]
        
        # Handle emi_date
        if 'emi_date' in loan:
            if isinstance(loan['emi_date'], pd.Timestamp):
                loan['emi_date'] = loan['emi_date'].day
            elif isinstance(loan['emi_date'], (int, float)):
                loan['emi_date'] = int(loan['emi_date'])
        
        # Skip if principal is missing
        if 'principal' not in loan or pd.isna(loan.get('principal')):
            print(f"Row {index + 1}: Skipped - missing principal")
            continue
        
        # Set defaults
        if 'interest' not in loan or pd.isna(loan.get('interest')):
            loan['interest'] = 0.0
        if 'start_date' not in loan:
            loan['start_date'] = datetime.now()
        if 'end_date' not in loan:
            loan['end_date'] = loan.get('start_date', datetime.now())
        if 'emi_date' not in loan:
            loan['emi_date'] = 1
        if 'current_installment_number' not in loan:
            loan['current_installment_number'] = 0
        
        # Add all other columns as additional fields
        for col in df.columns:
            col_lower = str(col).strip().lower().replace(' ', '_').replace('-', '_')
            mapped = ['principal', 'interest', 'start_date', 'end_date', 'emi_date', 
                     'current_installment_number', 'current_emi_date']
            if col_lower not in [m.lower() for m in mapped] and col_lower not in ['id', '_id']:
                if pd.notna(row[col]):
                    value = row[col]
                    if isinstance(value, pd.Timestamp):
                        value = value.to_pydatetime()
                    loan[col_lower] = value
        
        loans_to_insert.append(loan)
        print(f"Row {index + 1}: Prepared loan - Principal: {loan.get('principal')}, Interest: {loan.get('interest')}")
    
    # Insert loans
    if loans_to_insert:
        print(f"\nInserting {len(loans_to_insert)} loans...")
        result = await collection.insert_many(loans_to_insert)
        print(f"✓ Successfully imported {len(result.inserted_ids)} loans!")
    else:
        print("No valid loans to insert")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(load_loans())
