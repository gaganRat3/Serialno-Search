# 🔧 DIAGNOSTIC & TROUBLESHOOTING GUIDE

## Quick Diagnosis Commands

### 1. Check if cache exists
```bash
# List all cache files
ls -lah media/excel_cache/

# Check file sizes
du -sh media/excel_cache/

# Count cached files
ls media/excel_cache/ | wc -l
```

Expected output:
```
abc123def_df.pkl  (1.2 MB)  # DataFrame cache
abc123def_img.pkl  (850 KB)  # Image cache
```

---

### 2. Verify Excel file format
```bash
# List uploaded Excel files
ls -lah media/excel_files/

# Show columns in Excel file
python manage.py shell << EOF
import openpyxl
wb = openpyxl.load_workbook('media/excel_files/Girls_Biodata.xlsx')
sheet = wb.active
print("Column names:", [cell.value for cell in sheet[1]])
print("Total rows:", sheet.max_row)
EOF
```

---

### 3. Test DOB parsing directly
```bash
python manage.py shell << EOF
import pandas as pd
from datetime import date

# Test case 1: String input
dob_input = "06-05-2007"
dob_dt = pd.to_datetime(dob_input, format='%d-%m-%Y', errors='coerce')
print(f"String input test: {dob_input} -> {dob_dt} -> {dob_dt.strftime('%d-%m-%Y')}")

# Test case 2: Date object input
dob_input = date(2007, 5, 6)
dob_dt = pd.to_datetime(dob_input)
print(f"Date object test: {dob_input} -> {dob_dt} -> {dob_dt.strftime('%d-%m-%Y')}")
EOF
```

---

### 4. Check cache hash consistency
```bash
python manage.py shell << EOF
import os
import hashlib
from django.conf import settings
from biodata.models import ExcelFile

for excel_file in ExcelFile.objects.all():
    file_path = excel_file.file.path
    
    # Calculate hash like models.py does
    mtime = str(os.path.getmtime(file_path))
    cache_key = file_path + '_' + mtime
    file_hash = hashlib.md5(cache_key.encode('utf-8')).hexdigest()
    
    cache_dir = os.path.join(settings.MEDIA_ROOT, 'excel_cache')
    df_cache = os.path.join(cache_dir, f"{file_hash}_df.pkl")
    
    exists = os.path.exists(df_cache)
    print(f"File: {excel_file.file.name}")
    print(f"  Hash: {file_hash}")
    print(f"  Cache exists: {exists} {'✓' if exists else '✗'}")
    print()
EOF
```

---

### 5. Debug single Excel file
```bash
python manage.py shell << EOF
import pandas as pd
import pickle
import os
from django.conf import settings

# Pick one Excel file
excel_path = 'media/excel_files/Girls_Biodata.xlsx'

# Read directly from Excel
df = pd.read_excel(excel_path)

print("Excel file stats:")
print(f"  Columns: {list(df.columns)}")
print(f"  Total rows: {len(df)}")
print(f"  Data types:")
for col in df.columns:
    print(f"    {col}: {df[col].dtype}")

# Check DOB column
dob_col = None
for col in df.columns:
    if col.lower() == 'dob':
        dob_col = col
        break

if dob_col:
    print(f"\nDOB column '{dob_col}':")
    print(f"  Sample values: {df[dob_col].head(10).tolist()}")
    print(f"  Unique values: {df[dob_col].nunique()}")
    print(f"  Null count: {df[dob_col].isnull().sum()}")
else:
    print("  ✗ DOB column not found!")
EOF
```

---

### 6. Test search manually
```bash
python manage.py shell << EOF
import pandas as pd
from datetime import date

# Simulate search
excel_path = 'media/excel_files/Girls_Biodata.xlsx'
search_dob = '06-05-2007'

df = pd.read_excel(excel_path)

# Find DOB column
dob_col = None
for col in df.columns:
    if col.lower() == 'dob':
        dob_col = col
        break

if dob_col:
    # Parse Excel DOB values
    def parse_dob(val):
        try:
            return pd.to_datetime(val, format='%d-%m-%Y')
        except:
            return pd.NaT
    
    df['dob_parsed'] = df[dob_col].apply(parse_dob)
    df['dob_str'] = df['dob_parsed'].dt.strftime('%d-%m-%Y')
    
    # Match
    matches = df[df['dob_str'] == search_dob]
    
    print(f"Search for DOB: {search_dob}")
    print(f"Matches found: {len(matches)}")
    if len(matches) > 0:
        print("First match:")
        print(matches.iloc[0][['candidate_name', 'dob_str']].to_string() if 'candidate_name' in df.columns else matches.iloc[0])
EOF
```

---

### 7. View recent Django logs
```bash
# On development server (check console output)
# Look for lines starting with "✓" or "✗"

# Or check Django logs file
tail -100 logs/django.log | grep -E "DOB|cache|✓|✗"
```

---

### 8. Clear and regenerate cache
```bash
# Option 1: Full regeneration
python manage.py regenerate_excel_cache --clear

# Option 2: Specific file
python manage.py regenerate_excel_cache --file-id 1

# Option 3: Manual verification
python manage.py shell << EOF
from biodata.models import ExcelFile
excel_file = ExcelFile.objects.first()
excel_file.save()  # Triggers cache generation
print("Cache regenerated for:", excel_file.file.name)
EOF
```

---

## Common Issues & Solutions

### Issue #1: "No results found" for known DOB

**Diagnosis:**
```bash
# Check if Excel file has the DOB
python manage.py shell << EOF
import pandas as pd
df = pd.read_excel('media/excel_files/Girls_Biodata.xlsx')
search_dob = '06-05-2007'
print("DOBs in file:", df['dob'].unique()[:20])
print(f"Search DOB present: {search_dob in df['dob'].values}")
EOF
```

**Solutions:**
- [ ] Verify DOB format in Excel matches `DD-MM-YYYY`
- [ ] Check for extra spaces: `df['dob'] = df['dob'].str.strip()`
- [ ] Regenerate cache: `python manage.py regenerate_excel_cache --clear`

---

### Issue #2: Cache files not being created

**Diagnosis:**
```bash
# Check cache directory
ls -la media/excel_cache/

# Check file permissions
touch media/excel_cache/test.txt
```

**Solutions:**
- [ ] Ensure `media/` directory exists: `mkdir -p media/excel_cache`
- [ ] Fix permissions: `chmod 755 media/`
- [ ] Check disk space: `df -h media/`

---

### Issue #3: Slow search performance

**Diagnosis:**
```bash
# Check if cache is being used
python manage.py regenerate_excel_cache
# Monitor time taken - should be < 5 seconds

# Check file sizes
du -sh media/excel_files/
du -sh media/excel_cache/
```

**Solutions:**
- [ ] Cache may not exist - regenerate it
- [ ] Excel file may be too large - split into smaller files
- [ ] Database may need optimization

---

### Issue #4: Gender filter not working

**Diagnosis:**
```bash
# Check Excel filenames
ls media/excel_files/

# Check what's in the database
python manage.py shell << EOF
from biodata.models import ExcelFile
for ef in ExcelFile.objects.all():
    print(f"File: {ef.file.name}")
    print(f"  Contains 'Girls': {'Girls' in ef.file.name}")
    print(f"  Contains 'Boys': {'Boys' in ef.file.name}")
EOF
```

**Solutions:**
- [ ] Rename Excel files to include "Girls" or "Boys"
  - Good: `Girls_Biodata_2025.xlsx`
  - Bad: `Candidates_List.xlsx` (won't filter)
- [ ] Update file names in admin panel

---

## Performance Testing

### Benchmark before/after fix
```bash
python manage.py shell << EOF
import time
from django.test import Client

client = Client()

# Simulate search requests
for i in range(5):
    start = time.time()
    response = client.post('/serial-search/', {
        'dob': '06-05-2007',
        'gender': 'Female'
    })
    elapsed = time.time() - start
    print(f"Request {i+1}: {elapsed:.2f}s - Status: {response.status_code}")
EOF
```

**Expected times:**
- Without cache: 2-10 seconds per search
- With cache: 0.1-0.5 seconds per search

---

## Database Checks

### Verify ExcelFile entries
```bash
python manage.py shell << EOF
from biodata.models import ExcelFile
print(f"Total Excel files uploaded: {ExcelFile.objects.count()}")
for ef in ExcelFile.objects.all():
    print(f"  - {ef.file.name} (uploaded: {ef.uploaded_at})")
EOF
```

### Verify CandidateBiodata entries
```bash
python manage.py shell << EOF
from biodata.models import CandidateBiodata
print(f"Total candidates: {CandidateBiodata.objects.count()}")
# Check recent additions
recent = CandidateBiodata.objects.latest('submitted_at')
print(f"Latest: {recent.candidate_name} ({recent.submitted_at})")
EOF
```

---

## Emergency Recovery

If something breaks completely:

```bash
# 1. Stop the server
# Ctrl+C in terminal

# 2. Clear broken cache
rm -rf media/excel_cache/

# 3. Reset code to known good state
git status
git diff biodata/models.py
git diff biodata/views.py

# 4. Revert if needed
git checkout biodata/models.py biodata/views.py

# 5. Restart
python manage.py migrate
python manage.py regenerate_excel_cache --clear
python manage.py runserver
```

---

## Getting Help

When reporting issues, include:
1. Django log output (last 50 lines)
2. Excel filename and row count
3. DOB you searched for
4. Gender selected
5. Output of: `python manage.py regenerate_excel_cache`
6. Output of: `ls -la media/excel_cache/`

---
