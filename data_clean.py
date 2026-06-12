import pandas as pd
import os

all_clients = {}

def clean_str(val):
    if pd.isna(val) or str(val).strip().lower() in ['nan', 'null', '', 'none', '-']: 
        return ""
    return str(val).strip().replace('\xa0', '')

print("🔍 Scanning folder for Excel files...")

target_files = ['1.111 IRS Clients New 2024.xlsx', 'Filing status TY-2024-2025.xlsx', 'Filing status TY-2025.xlsx']

for file_name in target_files:
    if not os.path.exists(file_name):
        continue
        
    print(f"📄 Full Scanning: {file_name}")
    try:
        df_file = pd.read_excel(file_name, header=None, engine='openpyxl')
        rows_list = df_file.values.tolist()
        
        if not rows_list:
            continue
            
        header_cols = None
        header_row_idx = -1
        
        # Header row dhoondna jahan columns ke naam hon
        for idx, row in enumerate(rows_list):
            row_str = [str(v).upper().strip() for v in row]
            if any('NAME' in s or 'FILER' in s or 'PROP' in s or 'S#' in s or 'CLIENT' in s or 'PARTICULARS' in s for s in row_str):
                header_cols = row_str
                header_row_idx = idx
                break
                
        if header_cols is None:
            header_cols = [str(v).upper().strip() for v in rows_list[0]]
            header_row_idx = -1
            
        name_col_idx = -1
        for i, col_name in enumerate(header_cols):
            if any(x in col_name for x in ['NAME OF FIRM', 'FILER NAME', 'NAME', 'PROP', 'CLIENT', 'PARTICULARS']):
                name_col_idx = i
                break
                
        if name_col_idx == -1:
            name_col_idx = 1 if len(header_cols) > 1 else 0
            
        start_row = header_row_idx + 1
        
        for row in rows_list[start_row:]:
            if name_col_idx >= len(row):
                continue
                
            name = clean_str(row[name_col_idx]).upper()
            if not name or any(x in name for x in ["NAME", "FILER", "PROP", "S#", "TOTAL", "UNNAMED", "CLIENT DETAILS"]):
                continue
                
            if name not in all_clients:
                all_clients[name] = {
                    'NAME': name, 'TYPE': 'Client', 
                    'NTN': '', 'CNIC': '', 
                    'FBR_PASS': '', 'FBR_PIN': '', 
                    'SRB_PASS': '', 'SRB_PIN': '', 
                    'EMAIL': '', 'PHONE': ''
                }
                
            f_upper = file_name.upper()
            if "2024-2025" in f_upper:
                all_clients[name]['TYPE'] = 'TY 2024-2025'
            elif "2025" in f_upper:
                all_clients[name]['TYPE'] = 'TY 2025'

            # ⚡ SUPER FLEXIBLE COLUMN CHECKING (Yahan tabdeeli ki hai)
            for i, col_name in enumerate(header_cols):
                if i >= len(row):
                    continue
                val = clean_str(row[i])
                if not val: 
                    continue
                
                # Loose matching taake shortcut waale naam bhi extract ho sakein
                if 'NTN' in col_name: 
                    all_clients[name]['NTN'] = val
                elif 'CNIC' in col_name: 
                    all_clients[name]['CNIC'] = val
                elif 'EMAIL' in col_name or 'E-MAIL' in col_name: 
                    all_clients[name]['EMAIL'] = val
                elif 'PHONE' in col_name or 'MOBILE' in col_name or 'CONTACT' in col_name: 
                    all_clients[name]['PHONE'] = val
                    
                # Password ke liye har qism ka matching word track karna
                elif any(x in col_name for x in ['PASS', 'PASSWORD', 'P.W', 'PW']):
                    if 'SRB' in col_name: 
                        all_clients[name]['SRB_PASS'] = val
                    else: 
                        if not all_clients[name]['FBR_PASS']:
                            all_clients[name]['FBR_PASS'] = val
                        else:
                            all_clients[name]['SRB_PASS'] = val
                            
                # PIN ya CODE ke liye dynamic checking
                elif any(x in col_name for x in ['PIN', 'CODE', 'P.I.N']):
                    if 'SRB' in col_name: 
                        all_clients[name]['SRB_PIN'] = val
                    else: 
                        if not all_clients[name]['FBR_PIN']:
                            all_clients[name]['FBR_PIN'] = val
                        else:
                            all_clients[name]['SRB_PIN'] = val
                        
    except Exception as e:
        print(f"⚠️ Error reading {file_name}: {e}")

if all_clients:
    final_df = pd.DataFrame(all_clients.values())
    final_df.to_csv("baba_clients_clean.csv", index=False)
    print("\n==================================================")
    print(f"🎉 MUBARAK HO! SAARA DATA PERFECTLY MERGE HO GAYA!")
    print(f"📊 Total Unique Clients Found: {len(final_df)}")
    print("💾 File saved as: baba_clients_clean.csv")
    print("==================================================")