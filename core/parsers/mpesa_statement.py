import re

import camelot
import numpy as np
import pandas as pd
from pypdf import PdfReader
from datetime import datetime


def parse_date(date_str):
    return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')

def parse_amount(amount):
    try:
        return float(re.sub(',', '', amount.strip('-')))
    except:
        if isinstance(amount, float) or isinstance(amount, int):
            return amount
        else:
            # maybe None
            print(f"Couldn't parse amount! Setting to 0: Original value: {amount}")
            return 0

def clean_and_convert(df):
    missing_strings = ['NaN', 'nan', 'Null', 'null', 'None', 'N/A', 'NAN', 'NULL']
    clean_df = df.replace(missing_strings, np.nan)
    clean_df = clean_df.replace(r'^\s*$', np.nan, regex=True)

    for col in df.columns:
        try:
            clean_df[col] = pd.to_numeric(clean_df[col], errors="ignore")
        except:
            pass
    return clean_df

def get_name_from_details(details, category="paid in"):
    # get name at the end of the detail
    pattern = r"[A-Z][a-z]*(?:\s+[A-Z][a-z]*)*\b%\$"

    if category == "paid in":
        pattern = r"from(?:\s*[-–]?\s*\d{4,}|\s*[-–]?\s*2547\*{6}\d{3})?\s*(?P<sender>[\w\s&.-]+)"
        m = re.search(pattern, details)
        if m:
            return m.group("sender").strip()
        
    elif category == "withdrawn":
        patterns = [r"to(?:\s*[--]?\s*\d{4,}\s[--]?)?\s*(?P<receiver>[\w\s]+)",
            r"(?P<receiver>M-Shwari Deposit)",
            ]
        customer_transfer = [
            r"Transfer to(?:\s*[--]?\s*07\*{6}\d{3})?\s*(?P<receiver>[\w\s]+)",
            r"Transfer to(?:\s*[--]?\s*2547\*{6}\d{3})?\s*(?P<receiver>[\w\s]+)"
        ]
        if "Customer" in details:
            for pattern in customer_transfer:
                m = re.search(pattern, details)
                if m:
                    #print("Pattern used: ", pattern)
                    return m.group('receiver').strip()
        else:
            for pattern in patterns:
                m = re.search(pattern, details)
                if m:
                    #print("Pattern used: ", pattern)
                    return m.group('receiver').strip()
    
    return None

def parse_mpesa_statement(path, passkey):
    print("[+] Reading pdf")
    tables = camelot.read_pdf(path, password=passkey, pages="all")
    pdf = PdfReader(path, password=passkey)
    page1 = pdf.pages[0]

    # search mobile no
    print("[+] Extracting wallet id")
    phone_number = ""
    num = re.search(r"Mobile Number:\s*(?P<number>\d{10})", page1.extract_text())
    if num:
        phone_number = num.group('number').strip()

    summary_table = tables[0].df
    transactions_df = None

    print("[+] Combining tables")
    # combine transaction tables
    for idx in range(1, tables.n):
        if transactions_df is None:
            transactions_df = tables[idx].df
        else:
            transactions_df = pd.concat([transactions_df, tables[idx].df])

    # clean
    print("[+] Recontruct data tables")
    headers = transactions_df[0][0]
    columns = headers.tolist()[0].split("\n")
    rest = transactions_df.iloc[1:].reset_index(drop=True)
    complete_df = pd.DataFrame(columns=columns)

    for idx, row in rest.iterrows():
        complete_df.loc[idx] = row.values

    print("[+] Cleaning..")
    clean_df = clean_and_convert(complete_df)
    # get paid out
    paid_out_df = complete_df[complete_df['Withdrawn'].notna()]
    paid_in_df = clean_df[clean_df["Paid In"].notna()]

    to_db = []

    print("[+] Add expenses")
    # add expense
    for index, row in paid_out_df.iterrows():
        receiver = get_name_from_details(row['Details'], category="withdrawn")
        if receiver:
            to_db.append((row['Receipt No.'], phone_number, receiver, parse_amount(row['Withdrawn']),
                        'Expense', parse_date(row['Completion Time']), row['Details']))


    print("[+] Add incomes")
    for index, row in paid_in_df.iterrows():
        from_ = get_name_from_details(row['Details'])
        if from_:
            to_db.append((row['Receipt No.'], phone_number, receiver, parse_amount(row['Paid In']),
                        'Income', parse_date(row['Completion Time']), row['Details']))


    return to_db

if __name__ == "__main__":
    from dataproviders.finance_tracker_data import Database
    passkey = ""
    path = "C:\\Users\\Administrator\\Personal-Projects\\Finance tracking\\Finance tracking\\core\\parsers\\MPESA_Statement_2025-05-15_to_2025-08-15_2547xxxxxx125.pdf"

    fdb = Database()
    data = parse_mpesa_statement(path=path, passkey=passkey)
    if data:
        print("Adding to db")
        fdb.add_transactions(data)
