# Import Loan Details from Excel

## Summary of Changes

1. ✅ **Updated Loan Model** - Now accepts additional fields dynamically from Excel
2. ✅ **Added pandas and openpyxl** - Required for reading Excel files
3. ✅ **Created Import API Endpoint** - `/loans/import-excel` (POST) accepts file upload
4. ✅ **Created Import Script** - `backend/load_excel.py` for direct import

## Option 1: Use API Endpoint (Recommended)

The API endpoint accepts file uploads and automatically:
- Deletes all existing loans
- Maps Excel columns to loan fields (flexible column name matching)
- Stores all additional columns from Excel
- Returns import summary

### Steps:
1. Open API docs: http://localhost:8000/docs
2. Find `/loans/import-excel` endpoint
3. Click "Try it out"
4. Upload "Loan Details.xlsx"
5. Click "Execute"

### Or use curl:
```bash
curl -X POST "http://localhost:8000/loans/import-excel" \
  -F "file=@Loan Details.xlsx"
```

## Option 2: Use Import Script

### Steps:
1. Copy Excel file to backend directory:
   ```powershell
   Copy-Item "Loan Details.xlsx" "backend/Loan Details.xlsx"
   ```

2. Run the import script inside the container:
   ```bash
   docker compose exec backend python load_excel.py
   ```

## Column Mapping

The system automatically maps Excel columns to loan fields (case-insensitive):

| Loan Field | Excel Column Names (examples) |
|------------|------------------------------|
| principal | Principal, Amount, P |
| interest | Interest, Rate, I, % |
| start_date | Start Date, Start, Loan Start |
| end_date | End Date, End, Loan End |
| emi_date | EMI Date, EMI, Due Date, Due |
| current_installment_number | Current Installment, Installment, Inst, No |
| current_emi_date | Current EMI Date, Current Due |

**All other columns** from Excel will be stored as additional fields with normalized names (spaces → underscores, lowercase).

## After Import

- All old loans are deleted
- New loans from Excel are imported
- Visit http://localhost:5173/loans to see the imported data
- The loan list will display all fields from the Excel file
