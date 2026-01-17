from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
import pandas as pd
from datetime import datetime
from app.db.mongo import get_database
from motor.motor_asyncio import AsyncIOMotorClient
import io
import os
from pathlib import Path

router = APIRouter()

@router.get("/excel-columns")
async def get_excel_columns():
    """Get columns from Loan Details.xlsx file"""
    try:
        # Try multiple possible paths
        possible_paths = [
            Path("/app/../Loan Details.xlsx"),
            Path("/app/Loan Details.xlsx"),
            Path("../Loan Details.xlsx"),
            Path("Loan Details.xlsx"),
        ]
        
        excel_path = None
        for path in possible_paths:
            if path.exists():
                excel_path = path
                break
        
        if not excel_path:
            return JSONResponse({
                "error": "Excel file not found",
                "message": "Please upload the file using /loans/import-excel endpoint"
            })
        
        df = pd.read_excel(excel_path)
        return JSONResponse({
            "columns": df.columns.tolist(),
            "row_count": len(df),
            "sample_row": df.iloc[0].to_dict() if len(df) > 0 else {}
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading Excel: {str(e)}")

@router.post("/import-excel")
async def import_loans_from_excel(file: UploadFile = File(...)):
    """Import loans from uploaded Excel file"""
    try:
        # Read Excel file
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        print(f"Found {len(df)} rows")
        print(f"Columns: {df.columns.tolist()}")
        
        # Get database
        db = await get_database()
        collection = db.loans
        
        # Delete all existing loans
        await collection.delete_many({})
        
        # Prepare loans for insertion
        loans_to_insert = []
        
        for index, row in df.iterrows():
            loan = {}
            
            # Map common column names to fields
            column_mapping = {
                'principal': ['Principal', 'principal', 'PRINCIPAL', 'Principal Amount', 'Amount', 'P', 'p'],
                'interest': ['Interest', 'interest', 'INTEREST', 'Interest Rate', 'Rate', 'I', 'i', '%'],
                'start_date': ['Start Date', 'start_date', 'START_DATE', 'Start', 'Loan Start', 'Start Date', 'start'],
                'end_date': ['End Date', 'end_date', 'END_DATE', 'End', 'Loan End', 'End Date', 'end'],
                'emi_date': ['EMI Date', 'emi_date', 'EMI_DATE', 'EMI', 'Due Date', 'Due'],
                'current_installment_number': ['Current Installment', 'current_installment', 'Installment', 'INSTALLMENT', 'Inst', 'No'],
                'current_emi_date': ['Current EMI Date', 'current_emi_date', 'Current Due Date', 'Current Due'],
            }
            
            # Find matching columns (case-insensitive)
            for field, possible_names in column_mapping.items():
                for col_name in df.columns:
                    if str(col_name).strip().lower() in [str(n).lower() for n in possible_names]:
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
                            if field != 'current_emi_date':  # current_emi_date is optional
                                del loan[field]
            
            # Handle emi_date (should be integer day of month)
            if 'emi_date' in loan:
                if isinstance(loan['emi_date'], pd.Timestamp):
                    loan['emi_date'] = loan['emi_date'].day
                elif isinstance(loan['emi_date'], (int, float)):
                    loan['emi_date'] = int(loan['emi_date'])
                elif isinstance(loan['emi_date'], str):
                    try:
                        # Try to extract day from date string
                        date_obj = pd.to_datetime(loan['emi_date'])
                        loan['emi_date'] = date_obj.day
                    except:
                        pass
            
            # Skip if principal is missing
            if 'principal' not in loan or pd.isna(loan.get('principal')):
                continue
            
            # Set defaults for required fields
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
                mapped_fields = [f.lower() for f in ['principal', 'interest', 'start_date', 'end_date', 
                                                      'emi_date', 'current_installment_number', 'current_emi_date']]
                if col_lower not in mapped_fields and col_lower not in ['id', '_id']:
                    if pd.notna(row[col]):
                        value = row[col]
                        # Convert dates if needed
                        if isinstance(value, pd.Timestamp):
                            value = value.to_pydatetime()
                        loan[col_lower] = value
            
            loans_to_insert.append(loan)
        
        # Insert loans
        if loans_to_insert:
            result = await collection.insert_many(loans_to_insert)
            return JSONResponse({
                "message": f"Successfully imported {len(result.inserted_ids)} loans",
                "count": len(result.inserted_ids),
                "columns_found": df.columns.tolist()
            })
        else:
            return JSONResponse({
                "message": "No valid loans found in file",
                "count": 0,
                "columns_found": df.columns.tolist()
            })
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error importing loans: {str(e)}")
