import sys
import os
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import pytz

async def load_loans_from_excel():
    """Load loans from Excel file and insert into MongoDB"""
    
    # Excel file path (relative to project root)
    excel_path = Path(__file__).parent.parent.parent / "Loan Details.xlsx"
    
    if not excel_path.exists():
        print(f"Error: Excel file not found at {excel_path}")
        return
    
    print(f"Reading Excel file: {excel_path}")
    
    # Read Excel file
    df = pd.read_excel(excel_path)
    
    print(f"Found {len(df)} rows")
    print(f"Columns: {df.columns.tolist()}")
    
    # MongoDB connection
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_uri)
    db = client.get_database("finance_app")
    collection = db.loans
    
    # Delete all existing loans
    print("Deleting existing loans...")
    result = await collection.delete_many({})
    print(f"Deleted {result.deleted_count} existing loans")
    
    # Prepare loans for insertion
    loans_to_insert = []
    
    for index, row in df.iterrows():
        loan = {}
        
        # Map columns (adjust based on actual Excel columns)
        # Common column mappings - adjust as needed
        column_mapping = {
            'principal': ['Principal', 'principal', 'PRINCIPAL', 'Principal Amount', 'Amount'],
            'interest': ['Interest', 'interest', 'INTEREST', 'Interest Rate', 'Rate'],
            'start_date': ['Start Date', 'start_date', 'START_DATE', 'Start', 'Loan Start'],
            'end_date': ['End Date', 'end_date', 'END_DATE', 'End', 'Loan End'],
            'emi_date': ['EMI Date', 'emi_date', 'EMI_DATE', 'EMI', 'Due Date'],
            'current_installment_number': ['Current Installment', 'current_installment', 'Installment', 'INSTALLMENT'],
            'current_emi_date': ['Current EMI Date', 'current_emi_date', 'Current Due Date'],
        }
        
        # Find matching columns
        for field, possible_names in column_mapping.items():
            for col_name in possible_names:
                if col_name in df.columns:
                    value = row[col_name]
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
                        del loan[field]
        
        # Handle emi_date (should be integer day of month)
        if 'emi_date' in loan:
            if isinstance(loan['emi_date'], pd.Timestamp):
                loan['emi_date'] = loan['emi_date'].day
            elif isinstance(loan['emi_date'], (int, float)):
                loan['emi_date'] = int(loan['emi_date'])
        
        # Ensure required fields have defaults if missing
        if 'principal' not in loan or pd.isna(loan.get('principal')):
            continue  # Skip if principal is missing
        
        if 'interest' not in loan:
            loan['interest'] = 0.0
        
        if 'start_date' not in loan:
            loan['start_date'] = datetime.now()
        
        if 'end_date' not in loan:
            # Default to 5 years from start if not provided
            loan['end_date'] = loan.get('start_date', datetime.now())
        
        if 'emi_date' not in loan:
            loan['emi_date'] = 1  # Default to 1st of month
        
        if 'current_installment_number' not in loan:
            loan['current_installment_number'] = 0
        
        # Add all other columns from Excel as additional fields
        for col in df.columns:
            col_lower = col.lower().replace(' ', '_').replace('-', '_')
            if col_lower not in ['principal', 'interest', 'start_date', 'end_date', 
                                'emi_date', 'current_installment_number', 'current_emi_date',
                                'id', '_id']:
                if pd.notna(row[col]):
                    loan[col_lower] = row[col]
        
        loans_to_insert.append(loan)
        print(f"Prepared loan {index + 1}: Principal={loan.get('principal')}, Interest={loan.get('interest')}")
    
    # Insert loans
    if loans_to_insert:
        print(f"\nInserting {len(loans_to_insert)} loans into database...")
        result = await collection.insert_many(loans_to_insert)
        print(f"Successfully inserted {len(result.inserted_ids)} loans")
    else:
        print("No valid loans to insert")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(load_loans_from_excel())
