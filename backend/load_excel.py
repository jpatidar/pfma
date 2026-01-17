"""Load loans from Excel file - Run inside container"""
import asyncio
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import os
import sys

async def load_loans():
    excel_path = "Loan Details.xlsx"
    
    if not os.path.exists(excel_path):
        print(f"Error: Excel file not found at {excel_path}")
        print("Make sure the file is copied to the backend directory")
        return
    
    print(f"Reading Excel file: {excel_path}")
    df = pd.read_excel(excel_path)
    
    print(f"\nFound {len(df)} rows")
    print(f"Columns: {df.columns.tolist()}\n")
    
    mongo_uri = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
    client = AsyncIOMotorClient(mongo_uri)
    db = client.get_database("finance_app")
    collection = db.loans
    
    # Delete all existing loans
    print("Deleting existing loans...")
    result = await collection.delete_many({})
    print(f"Deleted {result.deleted_count} existing loans\n")
    
    loans_to_insert = []
    
    for index, row in df.iterrows():
        loan = {}
        
        # Map columns (flexible matching)
        col_map = {
            'principal': ['principal', 'amount', 'p'],
            'interest': ['interest', 'rate', 'i', '%'],
            'start_date': ['start_date', 'start date', 'start'],
            'end_date': ['end_date', 'end date', 'end'],
            'emi_date': ['emi_date', 'emi date', 'emi', 'due date', 'due'],
            'current_installment_number': ['current_installment', 'installment', 'inst', 'no'],
            'current_emi_date': ['current_emi_date', 'current emi date'],
        }
        
        df_cols_lower = {str(c).strip().lower(): c for c in df.columns}
        for field, names in col_map.items():
            for name in names:
                if name in df_cols_lower:
                    val = row[df_cols_lower[name]]
                    if pd.notna(val):
                        loan[field] = val
                    break
        
        # Handle dates
        for field in ['start_date', 'end_date', 'current_emi_date']:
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
        
        # Skip if no principal
        if 'principal' not in loan or pd.isna(loan.get('principal')):
            continue
        
        # Defaults
        loan.setdefault('interest', 0.0)
        loan.setdefault('start_date', datetime.now())
        loan.setdefault('end_date', loan.get('start_date', datetime.now()))
        loan.setdefault('emi_date', 1)
        loan.setdefault('current_installment_number', 0)
        
        # Add all other columns
        for col in df.columns:
            col_lower = str(col).strip().lower().replace(' ', '_').replace('-', '_')
            mapped = ['principal', 'interest', 'start_date', 'end_date', 'emi_date',
                     'current_installment_number', 'current_emi_date']
            if col_lower not in [m.lower() for m in mapped] and col_lower not in ['id', '_id']:
                if pd.notna(row[col]):
                    val = row[col]
                    if isinstance(val, pd.Timestamp):
                        val = val.to_pydatetime()
                    loan[col_lower] = val
        
        loans_to_insert.append(loan)
        print(f"Row {index + 1}: Principal={loan.get('principal')}, Interest={loan.get('interest')}")
    
    if loans_to_insert:
        result = await collection.insert_many(loans_to_insert)
        print(f"\n✓ Successfully imported {len(result.inserted_ids)} loans!")
    else:
        print("No valid loans to insert")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(load_loans())
