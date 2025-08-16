import pandas as pd
from django.conf import settings
from pathlib import Path
from datetime import datetime


EXCEL_PATH = Path(settings.SERVICE_NOW_EXCEL)

def ensure_excel():
    if not EXCEL_PATH.exists():
        # Create an empty DataFrame with the required columns
        df = pd.DataFrame(columns=["Request_ID","User_Prompt","Application","Version","Status","Created_At"])
        # Save the DataFrame to an Excel file
        df.to_excel(EXCEL_PATH, index=False)


def append_request(user_prompt:str, app_name: str, version: str, status: str) -> int:    
    ensure_excel()
    
    # Load the existing Excel file
    df = pd.read_excel(EXCEL_PATH)
    
    # Generate a new Request ID
    req_id = int(datetime.now().timestamp())  # Use timestamp 
    
    # Create a new row with the provided data
    new_row = {
        "Request_ID": req_id,
        "User_Prompt": user_prompt,
        "Application": app_name,
        "Version": version,
        "Status": status,
        "Created_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    
    # Append the new row to the DataFrame
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    
    # Save the updated DataFrame back to the Excel file
    df.to_excel(EXCEL_PATH, index=False)
    
    return req_id    