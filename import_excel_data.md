# Import Excel Data Instructions

## Quick Import via API Docs

1. Open http://localhost:8000/docs
2. Find `/loans/import-excel` endpoint
3. Click "Try it out"
4. Click "Choose File" and select `Loan Details.xlsx`
5. Click "Execute"

The API will:
- ✅ Delete all existing loans
- ✅ Read all columns from Excel
- ✅ Map columns to loan schema fields
- ✅ Store ALL additional columns from Excel
- ✅ Import all rows

## Alternative: Direct File Import

If the Excel file is accessible to the container:

```bash
# Make sure the file is copied to backend directory first
Copy-Item "Loan Details.xlsx" "backend/Loan Details.xlsx" -Force

# Then call the import endpoint
# Use the API docs at http://localhost:8000/docs
# Or use Postman/curl to POST to http://localhost:8000/loans/import-excel
```

## After Import

1. Visit http://localhost:5173/loans
2. You'll see ALL fields from Excel displayed
3. Click "Edit" button on any loan to edit all fields
4. Click the ✏️ icon next to any field for quick edit

## Features

- ✅ Dynamic field display (shows ALL columns from Excel)
- ✅ Edit button on each loan card
- ✅ Field-level edit button (✏️ icon)
- ✅ Edit modal with all fields
- ✅ Proper formatting for dates, currency, numbers
