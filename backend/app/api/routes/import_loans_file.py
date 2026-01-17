"""Import loans from file path (for direct file access)"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
from datetime import datetime
from app.db.mongo import get_database
from pathlib import Path
import os

router = APIRouter()

@router.post("/import-from-file")
async def import_loans_from_file_path():
    """Import loans from Loan Details.xlsx in project root"""
    try:
        # Try to find the Excel file in various locations
        project_root = Path("/app").parent
        excel_paths = [
            project_root / "Loan Details.xlsx",
            Path("/app") / "Loan Details.xlsx",
            Path("../Loan Details.xlsx"),
        ]
        
        excel_path = None
        for path in excel_paths:
            if path.exists():
                excel_path = path
                break
        
        if not excel_path:
            raise HTTPException(status_code=404, detail="Loan Details.xlsx file not found. Please ensure it's in the project root or use /loans/import-excel to upload.")
        
        print(f"Reading Excel file from: {excel_path}")
        df = pd.read_excel(excel_path)
        
        print(f"Found {len(df)} rows")
        print(f"Columns: {df.columns.tolist()}")
        
        db = await get_database()
        collection = db.loans
        
        # Delete all existing loans
        result = await collection.delete_many({})
        print(f"Deleted {result.deleted_count} existing loans")
        
        loans_to_insert = []
        
        for index, row in df.iterrows():
            loan = {}
            
            # Flexible column mapping (case-insensitive)
            df_cols_lower = {str(col).strip().lower(): col for col in df.columns}
            
            # Standard field mappings
            mappings = {
                'principal': ['principal', 'amount', 'p'],
                'interest': ['interest', 'rate', 'i', '%', 'interest rate'],
                'start_date': ['start date', 'start_date', 'start', 'loan start', 'startdate'],
                'end_date': ['end date', 'end_date', 'end', 'loan end', 'enddate'],
                'emi_date': ['emi date', 'emi_date', 'emi', 'due date', 'due', 'emidate'],
                'current_installment_number': ['current installment', 'installment', 'inst', 'no', 'number', 'current_installment'],
                'current_emi_date': ['current emi date', 'current_emi_date', 'current due', 'currentdue'],
            }
            
            for field, possible_names in mappings.items():
                for name in possible_names:
                    if name in df_cols_lower:
                        value = row[df_cols_lower[name]]
                        if pd.notna(value):
                            loan[field] = value
                        break
            
            # Handle date columns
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
            
            # Set defaults
            loan.setdefault('interest', 0.0)
            loan.setdefault('start_date', datetime.now())
            loan.setdefault('end_date', loan.get('start_date', datetime.now()))
            loan.setdefault('emi_date', 1)
            loan.setdefault('current_installment_number', 0)
            
            # Add ALL other columns from Excel as additional fields
            for col in df.columns:
                col_original = col
                col_lower = str(col).strip().lower().replace(' ', '_').replace('-', '_')
                
                # Skip if already mapped
                mapped = ['principal', 'interest', 'start_date', 'end_date', 'emi_date',
                         'current_installment_number', 'current_emi_date']
                if col_lower in [m.lower() for m in mapped]:
                    continue
                if col_lower in ['id', '_id']:
                    continue
                
                # Add the column value (preserve original column name too)
                if pd.notna(row[col]):
                    value = row[col]
                    if isinstance(value, pd.Timestamp):
                        value = value.to_pydatetime()
                    # Store with normalized name
                    loan[col_lower] = value
                    # Also store original column name for reference
                    loan[f'_original_{col_lower}'] = str(col_original)
            
            loans_to_insert.append(loan)
            print(f"Row {index + 1}: Prepared - Principal={loan.get('principal')}")
        
        if loans_to_insert:
            result = await collection.insert_many(loans_to_insert)
            return JSONResponse({
                "message": f"Successfully imported {len(result.inserted_ids)} loans",
                "count": len(result.inserted_ids),
                "columns_found": df.columns.tolist(),
                "file_path": str(excel_path)
            })
        else:
            return JSONResponse({
                "message": "No valid loans found",
                "count": 0,
                "columns_found": df.columns.tolist()
            })
            
    except Exception as e:
        import traceback
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}\n{traceback.format_exc()}")
