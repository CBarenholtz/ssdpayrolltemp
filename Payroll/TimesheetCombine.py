import sys
if getattr(sys, 'frozen', False) and sys.platform == 'win32':
    import certifi
    import certifi_win32.wincerts
    certifi_win32.wincerts.CERTIFI_PEM = certifi.where()
    certifi.where =  certifi_win32.wincerts.where
    from certifi_win32.wincerts import generate_pem, verify_combined_pem
    if not verify_combined_pem():
        generate_pem()
import json
import os
import pandas as pd
from tkinter import Tk, filedialog, simpledialog, messagebox as mb
import csv
import requests
import platform
import math
from datetime import datetime
sys.path.append(os.path.join(sys.path[0], '..'))
from Library.emailssd import send_email_function
from Library.googlesheet import google_sheet
from Library.googledrive import google_drive

# Get the base path
if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.abspath(".")


horizontal_line = "====================================================================================================="

cost_per_hour = 'Cost Per Hour'
rate_per_hour = 'Rate Per Hour'
job_code = 'Job Code'
employee_code = 'EMPLOYEE CODE:'

ssdemail = send_email_function()
gsheet = google_sheet()
gdrive = google_drive()

def main():
    '''
    Instructions:
    1. Run the program to verify that no files are changed.
    2. Run the program with the debug variable set to False
    '''
    debug = False
    #'git1' in os.getcwd().lower()

    # Show pre-run checklist
    if not debug:
        root = Tk()
        root.withdraw()
        root.after(0, lambda: root.focus_force())

        checklist_message = """Before running payroll, please confirm you have completed the following:

a) Did you approve all PTO requests in Monday.com?
b) Did you approve all Reimbursement requests in Monday.com?
c) Did you add any new employees (if applicable)?
d) Is your Rendering spreadsheet in Monday up to date?

Click 'Yes' if all items are complete and you're ready to proceed."""

        proceed = mb.askyesno("Pre-Run Checklist", checklist_message)
        root.destroy()

        if not proceed:
            print("Payroll run cancelled by user. Please complete the checklist items and run again.")
            return

    if debug:
        email_address = 'cbarenholtz@proactovate.com' #, chousman@proactovate.com'#, yanky@proactovate.com'
        payroll_folder = 'Payroll\\Input'
        selected_start_date = '12/07/2025'
        selected_end_date = '12/30/2025'
        # selected_start_date = '10/27/2024'
        # selected_end_date = '11/09/2024'
        
    else:
        email_address = 'cbarenholtz@proactovate.com, chousman@proactovate.com, sjosowitz@susanstraussdesign.com'
        payroll_folder = select_folder()
        selected_start_date, selected_end_date = time_prompt()
        if not update_rendering_package_from_monday(debug):
            print("Warning: Failed to update rendering package from Monday.com")

        
    employee_info = get_employee_info()
    create_timesheet_from_api(debug, selected_start_date, selected_end_date)
    file_path, timesheet = load_timesheet()
    
    create_client_designer_rates(payroll_folder)

    create_designmanager_export(file_path, timesheet, email_address)
    create_smartpay_export(file_path, timesheet, email_address, employee_info, selected_end_date)
    report_data = generate_and_send_employee_hours_report(selected_start_date, selected_end_date, email_address)

    if  report_data is not None:
        root = Tk()
        root.withdraw()
        root.after(0, lambda: root.focus_force())
        is_final_run = mb.askyesno("Final Run", "Is this the final run?\n\nWould you like to send individual productivity emails to employees?")
        root.destroy()

        if is_final_run:
            selected = show_employee_selection_dialog(report_data)
            if selected:
                send_individual_productivity_emails(selected, selected_start_date, selected_end_date)
                print(f"Sent productivity emails to {len(selected)} employee(s).")
            else:
                print("No employees selected. Skipping individual emails.")

    pushup_data(selected_start_date, selected_end_date)
    print(horizontal_line)
    print("All Done!")
    
     # root = Tk()
    # root.withdraw()
    # mb.showinfo("All Done!", "Yay! That worked. The program finished running. You can find the files used in google drive folder SSD Payroll Files, in a folder named with today's date and the time.\n\n Thanks for using the program!")
    # root.destroy()
    # root.mainloop()

def select_folder():
    root = Tk()
    root.withdraw()
    folder_path = filedialog.askdirectory()
    required_files = ['LumpSum.csv', 'DoubleRateEmployees.csv', 'JobsRequiringComments.csv', 'DesignerTimeToDeduct.csv']

    while True:
        # Check for required files with exact names
        if not all(os.path.exists(os.path.join(folder_path, file)) for file in required_files):
            mb.showerror("Error", f"The selected folder does not contain all required files: {', '.join(required_files)}. Please select a different folder.")
            folder_path = filedialog.askdirectory()
            continue

        # Check for file that starts with "Hours Journal - Susan Strauss Hours Journal"
        files_in_folder = os.listdir(folder_path)
        hours_journal_file = None
        employees_file = None

        for file in files_in_folder:
            if file.startswith('Hours Journal - Susan Strauss Hours Journal'):
                hours_journal_file = file
            if file.startswith('Employees _ Managers _ Salespeople'):
                employees_file = file

        missing_files = []
        if not hours_journal_file:
            missing_files.append("file starting with 'Hours Journal - Susan Strauss Hours Journal'")
        if not employees_file:
            missing_files.append("file starting with 'Employees _ Managers _ Salespeople'")

        if missing_files:
            mb.showerror("Error", f"The selected folder does not contain: {', '.join(missing_files)}. Please select a different folder.")
            folder_path = filedialog.askdirectory()
        else:
            break

    root.destroy()
    return folder_path

def get_employee_info():
    employee_info = gsheet.read_from_googleSheet('Library\\credentials.json', 'Employee Info', 'EmployeeInfo')
    employee_info.to_csv('Payroll\\Input\\EmployeeInfo.csv', index=False)
    employee_info = pd.read_csv('Payroll\\Input\\EmployeeInfo.csv', dtype=str, keep_default_na=False)
    employee_info['TYPE'] = employee_info['TYPE'].str.strip()
    hourly_employees_with_zero_rate = employee_info[(employee_info['TYPE'] == 'Hourly') & (employee_info['AMOUNT'] == '0')]
    if not hourly_employees_with_zero_rate.empty:
        root = Tk()
        root.withdraw()
        employee_names_list = '\n'.join([f"    • {name}" for name in hourly_employees_with_zero_rate['EMPLOYEES:'].tolist()])
        continue_with_zero = mb.askquestion("Whoops!", f"Whoops! \n It looks like the following employees are set up as hourly, but have a rate of $0 in the Employee Info sheet:\n {employee_names_list}\n If this is intentional (like they're in Design Manager but not SmartPay), go ahead and click Yes to keep things running. \n If not, click No to stop the program.")
        if continue_with_zero == 'yes':
            root.destroy()
        else:
            raise ValueError("Please check the Employee Info and re-run the program.")
    return employee_info

def load_timesheet():
   
    file_path = 'Payroll\\Validation\\FingercheckTimesheet.csv'

    if not file_path:
        print("File not selected")
        exit()

    timesheet = pd.read_csv(file_path, encoding='cp1252', dtype={'EmployeeNumber': str, 'In Note': str, 'Out Note': str, 'Job Punched': str}, keep_default_na=False)
    return file_path,timesheet

def create_timesheet_from_api(debug, selected_start_date, selected_end_date):
    file_path = 'Payroll\\Generated\\Fingercheck.api.json'
    if not debug or not os.path.exists(file_path):
                create_timesheet_json_from_api(file_path, selected_start_date, selected_end_date)
    
    with open(file_path, 'r') as file:
        data = json.load(file)
    timesheet = pd.DataFrame(data)
   
    pd.set_option('display.float_format', '{:.4f}'.format)
    timesheet.sort_values(by=['EmployeeNumber', 'JobPunch', 'DateWorked', 'TimeIn'], inplace=True)
    timesheet = timesheet[['EmployeeNumber', 'LastFirst', 'DateWorked', 'Hours', 'JobPunch', 'JobDescriptionPunch', 'InNote', 'OutNote', 'TaskPunch']]
    timesheet.rename(columns={'JobPunch': 'Job Punched'}, inplace=True)
    timesheet.rename(columns={'JobDescriptionPunch': 'Job Description Punch'}, inplace=True)
    timesheet.rename(columns={'InNote': 'In Note'}, inplace=True)
    timesheet.rename(columns={'OutNote': 'Out Note'}, inplace=True)
    timesheet['Job Punched'] = timesheet['Job Punched'].str.lstrip('0')
    timesheet['In Note'] = timesheet['In Note'].fillna('')
    timesheet['Out Note'] = timesheet['Out Note'].fillna('')

    # Load Employee Info sheet
    employee_info = pd.read_csv('Payroll\\Input\\EmployeeInfo.csv', dtype=str, keep_default_na=False)
    employee_info['TYPE'] = employee_info['TYPE'].str.strip()

    # Merge Employee Info to include TYPE column
    timesheet = pd.merge(timesheet, employee_info[['EMPLOYEE CODE:', 'TYPE']], left_on='EmployeeNumber', right_on='EMPLOYEE CODE:', how='left', validate='many_to_one')
    timesheet.drop(columns=['EMPLOYEE CODE:'], inplace=True)

    # Load RenderingPackage.csv
    rendering_package_path = 'Payroll\\Input\\RenderingPackage.csv'
    rendering_package = pd.read_csv(rendering_package_path, dtype=str)
    rendering_package['JobCode'] = rendering_package['JobCode'].str.strip()

    def determine_non_billable(row):
    # Check if the task is "renderings" and the job is part of the rendering package
        if row['TaskPunch'] in ['01', '1'] and row['Job Punched'] in rendering_package['JobCode'].values:
            # If the employee type is "Designer," it should still be billable
            if row['TYPE'].strip().lower() == 'designer':
                return ''
            return '1'
        return ''

    timesheet['Non Billable'] = timesheet.apply(determine_non_billable, axis=1)

    if platform.system() == 'Windows':
        print("Running on Windows OS")
        date_format = '%#m/%#d/%Y'
    else:
        print("Not running on Windows OS")
        date_format = '%-m/%-d/%Y'

    timesheet['DateWorked'] = pd.to_datetime(timesheet['DateWorked']).dt.strftime(date_format) + " 0:00"
    timesheet['EmployeeNumber'] = timesheet['EmployeeNumber'].astype(str)
    timesheet['In Note'] = timesheet['In Note'].astype(str)
    timesheet['Out Note'] = timesheet['Out Note'].astype(str)
    timesheet['Job Punched'] = timesheet['Job Punched'].astype(str)
    
    timesheet.drop(columns=['TYPE'], inplace=True)

    timesheet.to_csv('Payroll\\Validation\\FingercheckTimesheet.csv', index=False)

def create_timesheet_json_from_api(file_path, selected_start_date, selected_end_date):
    
 
    url = "https://developer.fingercheck.com/api/v1/Reports/GetAllTimeCardsForDateRange"
    params = {
        "startDate": selected_start_date,
        "endDate": selected_end_date,
    }
    
    headers = {
        "apikey": "bb6b7bcf-0742-4de4-96a9-88b5f50d3b4a",
        "clientsecretkey": "cb6fffb7-235c-4a09-b950-2c882a7a5877"
    }
    response = requests.get(url, params=params, headers=headers, verify=False)

    # Check if the request was successful
    if response.status_code == 200:
        # Process the response data
        data = response.json()
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)
    else:
        print("API request failed with status code:", response.status_code)

def create_client_designer_rates(payroll_folder):
    # Find the file that starts with "Employees _ Managers _ Salespeople"
    employees_file = None
    for file in os.listdir(payroll_folder):
        if file.startswith('Employees _ Managers _ Salespeople'):
            employees_file = os.path.join(payroll_folder, file)
            break

    if not employees_file:
        raise ValueError("Could not find file starting with 'Employees _ Managers _ Salespeople' in the payroll folder")

    client_designer_rates = pd.read_excel(employees_file, header=None, usecols=[0, 1, 4, 6, 7, 8])
    client_designer_rates.columns = ['Employee', 'ClientName', 'RateNumber', 'RatePerHour', 'CostPerHour', 'AlwaysOverride']

    client_designer_rates['Employee'] = client_designer_rates['Employee'].ffill()
    
    #Phase 1
    client_designer_rates = client_designer_rates[(client_designer_rates['ClientName'].notnull()) & (client_designer_rates['ClientName'] != 'Employee Name')]
    client_designer_rates.loc[client_designer_rates['RatePerHour'] == 'Rate Per Hour', 'RatePerHour'] = ''
    client_designer_rates.loc[client_designer_rates['CostPerHour'] == cost_per_hour, 'CostPerHour'] = ''
    
    #Phase 2
    #client_designer_rates = client_designer_rates[(client_designer_rates['RateNumber'] == '1:') & (client_designer_rates['ClientName'].notnull())]
    
    client_designer_rates['ClientCode'] = client_designer_rates['ClientName'].str.split('/').str[0].str.strip().str.lstrip('0')
    client_designer_rates['ClientCode'] = client_designer_rates['ClientCode'].where(client_designer_rates['ClientCode'].str.isnumeric(), '')   
    client_designer_rates = client_designer_rates.drop(['AlwaysOverride', 'RateNumber'], axis=1)

    #Phase 1
    client_designer_rates.rename(columns={'Employee': 'Code',
                                          'ClientName': 'Client',
                                          'RatePerHour': 'Rate Per Hour',
                                          'CostPerHour': 'Cost Per Hour',
                                          'ClientCode': 'Job Code'}, inplace=True)
    
    client_designer_rates.to_csv('Payroll\\Generated\\ClientDesignerRates.csv', index=False)
    
def create_smartpay_export(file_path, timesheet, email_address, employee_info, selected_end_date):
    """
    Specs:
        Group all hours by employee
        Alyssa Patti and Alyssa Long Island should be combined
        Regular Hours have a code of 01
        Hours > 80 need to be split into a new line with a Code of 02 , If there are any lunch or holiday hours, they need to remain in the regular hours. (Example: Worked 90 including 4 Lunch = Regular: 84, Overtime: 6
        employees with two rates need to have code R0 for the second rate for smartpay
        Change columns to 'DateWorked', 'EmployeeNumber', 'Last', 'First', 'Code', 'Hours'
        Add 2 Smartpay header rows as follows:
            TC,,,,,
            000001,,,,,
        Export without column header row
    """       

    timesheet = pd.merge(timesheet, employee_info, left_on='EmployeeNumber', right_on=employee_code, how='left', validate='many_to_one')
    if timesheet[employee_code].isnull().any():
        null_records = timesheet[timesheet[employee_code].isnull()]
        export_path = os.path.join(os.path.dirname(file_path), 'Validation.MissingEmployeeInfo.csv')
        null_records.to_csv(export_path, index=False)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, 'Missing Employee Information', "The following employee(s) are missing information in the EmployeeInfo.csv file. Please update the file and re-run the program.")
        raise ValueError(f"Missing or Invalid Employee Info for:\n{null_records[['LastFirst', 'EmployeeNumber']].groupby(['LastFirst', 'EmployeeNumber']).size().reset_index(name='Count')}")
    
    employees_not_in_smartpay = employee_info[(employee_info['TYPE'] == 'Hourly') & (employee_info['AMOUNT'] == '0')]

    # Filter out employees where Payroll column is 'exclude'
    if 'Payroll' in employee_info.columns:
        excluded_employees = employee_info[employee_info['Payroll'].str.strip().str.lower() == 'exclude']
        timesheet = timesheet[~timesheet['EmployeeNumber'].isin(excluded_employees[employee_code])]
        print(f"Excluded {len(excluded_employees)} employee(s) from SmartPay export based on Payroll column")
        if not excluded_employees.empty:
            print("Excluded employees:", excluded_employees['EMPLOYEES:'].tolist())

    original_hours = timesheet.groupby(['TYPE', 'EmployeeNumber', 'LastFirst', 'AMOUNT'])['Hours'].sum().reset_index()
    original_hours.sort_values(by=['TYPE', 'LastFirst'], inplace=True)
    
    timesheet['DateWorked'] = pd.to_datetime(timesheet['DateWorked'])
    timesheet['Code'] = '01'
    
    designers = timesheet[timesheet['TYPE'].str.strip() == 'Designer']
    hourly_employees = timesheet[timesheet['TYPE'].str.strip() == 'Hourly']

    hourly_employees, hourly_to_compare = format_hourly_employees(hourly_employees)        
    designers, designer_to_compare = calculate_designer_pay(designers, file_path, email_address)

    doubled_employees = pd.read_csv("Payroll\\Input\\DoubleRateEmployees.csv", dtype=object)
    
    def update_employees(employees, doubled_employees):
        matched = pd.merge(employees, doubled_employees, how='inner', left_on="EmployeeNumber", right_on="EmployeeCode1", validate="m:1")
        matched['Code'] = 'R0'
        matched['EmployeeNumber'] = matched['EmployeeCode2']
        matched['LastFirst'] = matched['Name2']
        matched['EMPLOYEES:'] = matched['Name1']
        employees = employees[~employees['EmployeeNumber'].isin(matched['EmployeeCode1'])]
        matched = matched[['EmployeeNumber', 'LastFirst', 'Code', 'Hours', 'DateWorked']]
        return pd.concat([employees, matched], ignore_index=True)
    
    hourly_employees = update_employees(hourly_employees, doubled_employees)
    designers = update_employees(designers, doubled_employees)

    check_smartpay_to_hoursjournal(hourly_to_compare, designer_to_compare, email_address, file_path)
    
 

    timesheet = pd.concat([hourly_employees, designers], axis=0, ignore_index=True)

    timesheet['Hours'] = timesheet['Hours'].round(4)
    latest_date = timesheet['DateWorked'].max()
    timesheet['DateWorked'] = latest_date.strftime('%m/%d/%Y') if not pd.isnull(latest_date) else ''
    timesheet = timesheet.loc[~timesheet['EmployeeNumber'].isin(employees_not_in_smartpay[employee_code])]
    current_hours = timesheet.groupby(['LastFirst'])['Hours'].sum().reset_index()
    current_hours.rename(columns={'Hours': 'CurrentHours'}, inplace=True)
    original_hours = pd.merge(original_hours, current_hours, on=['LastFirst'], how='left', validate='1:1')
    original_hours.loc[original_hours['TYPE'] == 'Hourly', 'Difference'] = original_hours['CurrentHours'] - original_hours['Hours']
    print(original_hours)
    original_hours.to_csv('Payroll\\Validation\\Validation.SmartPay.csv', index=False)
    
     
    
    timesheet[['Last', 'First']] = timesheet['LastFirst'].str.split(', ', expand=True)
    timesheet = timesheet[['DateWorked', 'EmployeeNumber', 'Last', 'First', 'Code', 'Hours']]

    new_row = pd.DataFrame({'DateWorked': '000001'}, index=[0])
    timesheet = pd.concat([new_row, timesheet]).reset_index(drop=True)
    new_row2 = pd.DataFrame({'DateWorked': 'TC'}, index=[1])
    timesheet = pd.concat([new_row2, timesheet]).reset_index(drop=True)

    

    
    file_name = os.path.basename(file_path)
    file_name_without_extension = os.path.splitext(file_name)[0]
    export_path = os.path.join('Payroll\\Generated', f'{file_name_without_extension}.SmartPay.csv')
    timesheet.to_csv(export_path, index=False, header=False)
    local_path = os.path.dirname(os.path.abspath(export_path))
# Get all approved PTO
# Get all approved PTO
    pto_csv_path = get_approved_pto_requests_for_smartpay(selected_end_date)
    
    # Get reimbursements to add to payroll
    reimbursements_csv_path = get_reimbursements_for_smartpay()
    
    # Prepare email body
    employees_not_in_smartpay_html = employees_not_in_smartpay[['EMPLOYEES:', 'EMPLOYEE CODE:']].to_html(index=False)
    # Make column headers left aligned for all HTML tables
    employees_not_in_smartpay_html = employees_not_in_smartpay_html.replace('<th>', '<th style="text-align:left;">')

    email_body = 'Attached is the timesheet to import into Smart Pay. Please only import if it has already been checked against the hours journal.'

    if not employees_not_in_smartpay.empty:
        email_body = f'{email_body}<br>**<b>Additionally, the following employee(s) have a rate of $0 in the EmployeeInfo sheet. Please fix as soon as possible.</b>**<br>{employees_not_in_smartpay_html}'

    # Add PTO summary to email
    if pto_csv_path and os.path.exists(pto_csv_path):
        pto_df = pd.read_csv(pto_csv_path)

        # Calculate total PTO hours, handling NaN and empty values
        total_pto_hours = 0
        for hours in pto_df['Amount of PTO Hours']:
            try:
                if hours and str(hours).strip() and str(hours).lower() != 'nan':
                    total_pto_hours += float(hours)
            except:
                pass

        pto_html = pto_df[['Employee Name', 'Start Date', 'End Date', 'Amount of PTO Hours', 'Request Details']].to_html(index=False)
        pto_html = pto_html.replace('<th>', '<th style="text-align:left;">')
        email_body += f'<br><br><b>Approved PTO Requests ({len(pto_df)} total, {total_pto_hours} hours):</b><br>{pto_html}'

    # Add reimbursements to email
    if reimbursements_csv_path and os.path.exists(reimbursements_csv_path):
        reimb_df = pd.read_csv(reimbursements_csv_path)

        # Calculate total reimbursement amount
        total_reimb = 0
        for amount in reimb_df['Amount']:
            try:
                if amount and str(amount).strip():
                    # Remove $ and commas if present
                    amount_str = str(amount).replace('$', '').replace(',', '').strip()
                    total_reimb += float(amount_str)
            except:
                pass

        reimb_html = reimb_df[['Employee Name', 'Date of Purchase', 'Description', 'Amount']].to_html(index=False)
        reimb_html = reimb_html.replace('<th>', '<th style="text-align:left;">')
        email_body += f'<br><br><b>Reimbursements to Add to Payroll:</b><br>{reimb_html}'

    # Send email
    ssdemail.send_email(local_path, os.path.basename(export_path), email_address, "Timesheet for Smart Pay", email_body)
    print("Smartpay Import:", export_path) 
    print(horizontal_line)

def format_hourly_employees(hourly_employees):
    # Identify lunch/holiday hours
    hourly_employees['LunchHours'] = hourly_employees['Hours'].where(
        (hourly_employees['Job Description Punch'].str.contains('holiday', case=False)) |
        (hourly_employees['Job Description Punch'].str.contains('lunch', case=False)), 0
    )
    hourly_employees['Hours'] = hourly_employees['Hours'] - hourly_employees['LunchHours']
    check_hourly_totals = hourly_employees.copy()

    # Add a week number column (week starts on Sunday)
    hourly_employees['Week'] = pd.to_datetime(hourly_employees['DateWorked']).dt.isocalendar().week

    # Group by employee and week
    grouped = hourly_employees.groupby(['EmployeeNumber', 'EMPLOYEES:', 'LastFirst', 'Code', 'Week']).agg({
        'Hours': 'sum',
        'LunchHours': 'sum',
        'DateWorked': 'max'
    }).reset_index()

    # Calculate overtime per week
    grouped['OvertimeHours'] = (grouped['Hours'] - 40).where(grouped['Hours'] > 40, 0)
    grouped['Hours'] = grouped['Hours'] - grouped['OvertimeHours']
    grouped['Hours'] = grouped['Hours'] + grouped['LunchHours']
    grouped.drop('LunchHours', axis=1, inplace=True)

    # Create overtime rows
    overtime_rows = grouped[grouped['OvertimeHours'] > 0].copy()
    overtime_rows['Code'] = '02'
    overtime_rows['Hours'] = overtime_rows['OvertimeHours']

    # Combine regular and overtime rows
    grouped = pd.concat([grouped, overtime_rows], axis=0, ignore_index=True)
    grouped.drop('OvertimeHours', axis=1, inplace=True)

    # Remove week column for output
    grouped.drop('Week', axis=1, inplace=True)
    
    # Group by employee and week
    grouped = grouped.groupby(['EmployeeNumber', 'EMPLOYEES:', 'LastFirst', 'Code']).agg({
        'Hours': 'sum',
        'DateWorked': 'max'
    }).reset_index()    

    return grouped, check_hourly_totals

def calculate_designer_pay(designers, file_path, email_address):
    client_designer_rates = pd.read_csv('Payroll\\Generated\\ClientDesignerRates.csv', dtype={job_code: str, 'Code': str})
    client_designer_rates.rename(columns={'Code': 'EmployeeNumber'}, inplace=True)
    client_designer_rates = client_designer_rates.dropna(subset=[rate_per_hour, cost_per_hour, job_code], how='all')
    lump_sum = pd.read_csv('Payroll\\Input\\LumpSum.csv', dtype={'EmployeeCode': str, 'JobCode': str})
    lump_sum['EmployeeCode'] = lump_sum['EmployeeCode'].str.strip()
    lump_sum['JobCode'] = lump_sum['JobCode'].str.strip()
    print(lump_sum)
    invalid_rates = client_designer_rates[(client_designer_rates['Client'].isnull()) |
                            (client_designer_rates[rate_per_hour].isnull()) |
                            (client_designer_rates[cost_per_hour].isnull()) |
                            (client_designer_rates[job_code].isnull()) |
                            (client_designer_rates[rate_per_hour] == 0) |
                            (client_designer_rates[cost_per_hour] == 0) |
                            (client_designer_rates[job_code] == 0)]
        # We can't throw exception until this is cleaned up, so we're just exporting
    invalid_rates.to_csv('Payroll\\Generated\\ClientDesignerRates.InvalidRates.csv', index=False)
        
    client_designer_rates_primary_key = ['EmployeeNumber', job_code]
    duplicate_records = client_designer_rates[client_designer_rates.duplicated(subset=client_designer_rates_primary_key, keep=False)]
    if not duplicate_records.empty:
        raise ValueError(f"Duplicate records found:\n{duplicate_records}")

    designers = pd.merge(designers, client_designer_rates, left_on=['EmployeeNumber', 'Job Punched'], right_on=client_designer_rates_primary_key, how='left', validate='many_to_one')
    zero_cost_records = designers[(designers[cost_per_hour].isnull())]
    print("records with 0")
    print(zero_cost_records)
    zero_cost_records = pd.merge(zero_cost_records, lump_sum, left_on=['EmployeeNumber', 'Job Punched'], right_on=['EmployeeCode', 'JobCode'], how='left', indicator=True, validate='m:1')
    zero_cost_records = zero_cost_records[zero_cost_records['_merge'] == 'left_only']
    zero_cost_records.drop(columns=['_merge'], inplace=True)
    print("exclude lump")
    print(zero_cost_records)
    if not zero_cost_records.empty:
        export_path = os.path.join(os.path.dirname(file_path), 'Validation.ZeroCostRecords.csv')
        zero_cost_records.to_csv(export_path, index=False)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, 'Missing Timesheet Data', "The following employee(s) are missing time punch information with the clients below in Design Manager. Please fix this issue in Fingercheck and re-run the program.")

        raise ValueError(f"Invalid designer cost per hour:\n{zero_cost_records}")
    designers['Total Cost'] = designers['Hours'] * designers[cost_per_hour]
    designer_total_per_clients = designers
    designers = designers.groupby(['EmployeeNumber', 'EMPLOYEES:', 'LastFirst', 'Code']).agg({'Total Cost': 'sum', 'DateWorked': 'max'}).reset_index()
    designers.rename(columns={'Total Cost': 'Hours'}, inplace=True)
    
    deductions = pd.read_csv('Payroll\\Input\\DesignerTimeToDeduct.csv', dtype={'EmployeeNumber': str, 'Amount': float})
    deductions['Amount'] = deductions['Amount'].fillna(0)
    if (deductions['Amount'] > 0).any():
        deduction_list = '\n'.join([f"    • {row['EmployeeName']} - ${row['Amount']}" for _, row in deductions.iterrows() if row['Amount'] > 0])
        root = Tk()
        root.withdraw()
        root.after(0, lambda: root.focus_force())
        continue_with_deductions = mb.askquestion("Deductions Listed", f"The following deductions are listed on the DesignerTimeToDeduct.csv sheet in the Input folder:\n{deduction_list}\nDo you want to continue with these deductions?")
        if continue_with_deductions == 'yes':
            designers = pd.merge(designers, deductions, on=['EmployeeNumber'], how='left', validate='one_to_one')
            designers['Hours'] -= designers['Amount']
        else:
            if mb.askquestion("Clear Deductions", "Do you want to clear the deductions from the sheet?") == 'yes':
                deductions['Amount'] = 0
                deductions.to_csv('Payroll\\Input\\DesignerTimeToDeduct.csv', index=False)
        root.destroy()
        root.mainloop()
    
    #TODO: email any deductions listed
    
    designers['Hours'] = designers['Hours'] / 100
    designers = designers[['EmployeeNumber', 'EMPLOYEES:', 'LastFirst', 'Code', 'Hours', 'DateWorked']]
    return designers, designer_total_per_clients


def create_designmanager_export(file_path, timesheet, email_address):
    timesheet['DateWorked'] = pd.to_datetime(timesheet['DateWorked'])
    original_total_rows = len(timesheet)
    original_total_hours = timesheet['Hours'].sum()
    original_total_hours = round(original_total_hours, 4)

    missing_job_punched = timesheet[(timesheet['Job Punched'].isnull() | timesheet['Job Punched'].isna() | timesheet['Job Punched'].str.contains('None')) & (timesheet['Hours'] > 0)]
    if not missing_job_punched.empty:
        export_path = os.path.join(os.path.dirname(file_path), 'Validation.MissingJobPunched.csv')
        missing_job_punched.to_csv(export_path, index=False)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, 'Missing Job Punched', "The following employee(s) are missing a Job Punched value. Please update the file and re-run the program.")
        raise ValueError(f"Missing Job Punched for:\n{timesheet[timesheet['Job Punched'].isnull()]}")
   
    pay_month = timesheet['DateWorked'].dt.strftime('%m_%Y').unique()
    current_total_hours = 0
    current_total_rows = 0
    monthly_exports = []

    for month in pay_month:
        thismonth = timesheet[timesheet['DateWorked'].dt.strftime('%m_%Y') == month]
        selected_start_date = str(pd.to_datetime(thismonth['DateWorked']).min())
        selected_end_date = str(pd.to_datetime(thismonth['DateWorked']).max())
        
        thismonth['In Note'] = thismonth['In Note'].str.strip()
        thismonth['Out Note'] = ''

        while is_combinable(thismonth):
            thismonth = combine_rows(thismonth)

        change_in_note_to_design_service(thismonth)

        current_month_rows = len(thismonth)
        current_total_rows += current_month_rows
        current_month_hours = thismonth['Hours'].sum().round(4)
        current_total_hours += current_month_hours
        
        file_name = os.path.basename(file_path)
        file_name_without_extension = os.path.splitext(file_name)[0]
        export_path = os.path.join('Payroll\\Generated', f'{file_name_without_extension}.' + month + '.csv')
        thismonth.to_csv(export_path, index=False)
        monthly_exports.append((export_path, selected_start_date, selected_end_date))

    current_total_hours = round(current_total_hours, 4)
    with open('Payroll\\Validation\\Validation.DesignManager.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Validation", "Original", "Current"])
        writer.writerow(["Rows", original_total_rows, current_total_rows])
        writer.writerow(["Total Hours", original_total_hours, current_total_hours])

    if original_total_hours != current_total_hours:
        raise ValueError("Error: Totals do not match. Original: " + str(original_total_hours) + " Current: " + str(current_total_hours))
    
    for export_path, selected_start_date, selected_end_date in monthly_exports:
        print("Design Manager Import:", export_path)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, "Timesheet for Design Manager for " + pd.to_datetime(selected_start_date).strftime('%m/%d/%Y') + " to " + pd.to_datetime(selected_end_date).strftime('%m/%d/%Y'), 'Attached is the timesheet to import into Design Manager for ' + pd.to_datetime(selected_start_date).strftime('%m/%d/%Y') + ' to ' + pd.to_datetime(selected_end_date).strftime('%m/%d/%Y') + '. Please import and send back the hours journal when ready.')
    
    print(horizontal_line)

    if original_total_hours != current_total_hours:
        print("Final Error: Totals do not match")
    else:
        print("Final Check: Totals match")

def is_combinable(timesheet):
    combinable_records = timesheet.groupby(['EmployeeNumber', 'Job Punched']).filter(lambda x: len(x) > 1)
    non_combined_records = combinable_records[combinable_records['Hours'] < 0.227]
    return not non_combined_records.empty

def combine_rows(timesheet):
    timesheet['OriginalRow'] = timesheet.index + 1
    timesheet['Remove'] = False
    timesheet['AddedHours'] = 0.0000
    timesheet.sort_values(by=['EmployeeNumber', 'Job Punched', 'DateWorked'], inplace=True)
    timesheet.reset_index(drop=True, inplace=True)
    for i in range(len(timesheet)):
        row = timesheet.iloc[i]
        #TODO: Change 0.227 to be $25 based on actual hourly rate
        if row['Hours'] < 0.227: #25: # [0.227 = $25 at $110/hr]
            if i - 1 >= 0 and row['EmployeeNumber'] == timesheet.at[i - 1, 'EmployeeNumber'] and row['Job Punched'] == timesheet.at[i - 1, 'Job Punched'] and timesheet.at[i - 1, 'Remove'] == False:
                timesheet.at[i - 1, 'Hours'] += row['Hours']
                timesheet.at[i - 1, 'AddedHours'] += row['AddedHours'] + row['Hours']
                timesheet.at[i - 1, 'In Note'] = combine_str(timesheet.at[i - 1, 'In Note'], row['In Note'])
                timesheet.at[i, 'Hours'] = 0
                timesheet.at[i, 'Remove'] = True
            elif i + 1 < len(timesheet) and row['EmployeeNumber'] == timesheet.at[i + 1, 'EmployeeNumber'] and row['Job Punched'] == timesheet.at[i + 1, 'Job Punched'] and timesheet.at[i + 1, 'Remove'] == False:
                timesheet.at[i + 1, 'Hours'] += row['Hours']
                timesheet.at[i + 1, 'AddedHours'] += row['AddedHours'] + row['Hours']
                timesheet.at[i + 1, 'In Note'] = combine_str(row['In Note'], timesheet.at[i + 1, 'In Note'])
                timesheet.at[i, 'Hours'] = 0
                timesheet.at[i, 'Remove'] = True

    timesheet = timesheet[timesheet['Remove'] == False]

    timesheet['Hours'] = timesheet['Hours'].round(4)
    timesheet['AddedHours'] = timesheet['AddedHours'].round(4)
    timesheet['In Note'] = timesheet['In Note'].apply(lambda x: ', '.join(sorted({item: None for item in x.split(', ')}.keys(), key=x.split(', ').index)))

    timesheet.sort_values(by='OriginalRow', inplace=True)
    timesheet.drop(['Remove', 'OriginalRow', 'AddedHours'], axis=1, inplace=True)
    return timesheet


def combine_str(value1, value2):
    value1 = value1.strip() if value1 else ""
    value2 = value2.strip() if value2 else ""
    
    if value1 and value2: 
        return f"{value1}, {value2}"
    elif value1:
        return value1
    elif value2:
        return value2
    else:
        return ""
    
def change_in_note_to_design_service(data):
    #TODO: Verify that Client Name matches the Job Code
    jobs_requiring_comments = pd.read_csv('Payroll\\Input\\JobsRequiringComments.csv', na_values='', dtype=str)
    jobs_requiring_comments['Job Code'] = jobs_requiring_comments['Job Code'].str.strip()
    data.loc[~data['Job Punched'].isin(jobs_requiring_comments['Job Code']), 'In Note'] = 'Design Service'

def check_smartpay_to_hoursjournal(hourly_to_compare, designer_to_compare, email_address, file_path):
    # Find the hours journal file that starts with the specified name
    input_folder = 'Payroll\\Input'
    hours_journal_file = None
    for file in os.listdir(input_folder):
        if file.startswith('Hours Journal - Susan Strauss Hours Journal'):
            hours_journal_file = os.path.join(input_folder, file)
            break

    if not hours_journal_file:
        raise ValueError("Could not find Hours Journal file starting with 'Hours Journal - Susan Strauss Hours Journal' in the Input folder")

    hoursjournal = pd.read_excel(hours_journal_file)
    hours_journal = pd.DataFrame(hoursjournal)
    hours_journal = hours_journal.dropna(how='all', axis=0)
    hours_journal = hours_journal.dropna(how='all', axis=1)
    hours_journal['Employee'] = hours_journal['Hours Journal'].where(hours_journal.iloc[:, 2:].isnull().all(1))
    hours_journal['Employee'] = hours_journal['Employee'].fillna(method='ffill')
    hours_journal = hours_journal.dropna(axis=1, how='all').reset_index(drop=True)
    hours_journal[['EmployeeNumber', 'EmployeeName']] = hours_journal['Employee'].str.split(' / ', expand=True)
    hours_journal = hours_journal.dropna(subset=['EmployeeName', 'EmployeeNumber']).reset_index(drop=True)
    hours_journal['EmployeeNumber'] = hours_journal['EmployeeNumber'].astype(float).astype(int)
    hours_journal[['Job Punched', 'Job Description Punch']] = hours_journal['Hours Journal'].str.split(' / ', expand=True)
    hours_journal['Job Description Punch'] = hours_journal['Job Description Punch'].str.strip()
    hours_journal['Job Punched'] = hours_journal['Job Punched'].replace([pd.NA, pd.NaT, float('inf')], 0).astype(float).astype(int)
    hours_journal.rename(columns={hours_journal.columns[4]: 'DateWorked', hours_journal.columns[5]: 'HoursJournal Hours', hours_journal.columns[6]: 'HoursJournal Total Cost'}, inplace=True)
    hours_journal = hours_journal.dropna(subset=[hours_journal.columns[3]]).reset_index(drop=True)
    hours_journal['DateWorked'] = pd.to_datetime(hours_journal['DateWorked']).dt.strftime('%m/%d/%Y')
    hours_journal = hours_journal[['EmployeeNumber', 'DateWorked', 'Job Punched', 'Job Description Punch', 'HoursJournal Hours', 'HoursJournal Total Cost']]
    hourly_to_compare = hourly_to_compare[['EmployeeNumber', 'LastFirst', 'DateWorked', 'Job Punched', 'Job Description Punch', 'Hours']]
    designer_to_compare['DateWorked'] = pd.to_datetime(designer_to_compare['DateWorked']).dt.strftime('%m/%d/%Y')
    hourly_to_compare['DateWorked'] = pd.to_datetime(hourly_to_compare['DateWorked']).dt.strftime('%m/%d/%Y')
    hourly_to_compare = hourly_to_compare.groupby(['EmployeeNumber', 'LastFirst', 'Job Punched', 'Job Description Punch']).agg({'Hours':'sum'}).reset_index()
    hourly_to_compare[['Hours']] = hourly_to_compare[['Hours']].astype(float).round(4)
    hours_journal = hours_journal.groupby(['EmployeeNumber', 'Job Punched']).agg({'HoursJournal Total Cost': 'sum', 'HoursJournal Hours':'sum'}).reset_index()
    hours_journal[['HoursJournal Hours', 'HoursJournal Total Cost']] = hours_journal[['HoursJournal Hours', 'HoursJournal Total Cost']].astype(float).round(4)
    hours_journal['HoursJournal Total Cost'] = hours_journal['HoursJournal Total Cost'].apply(math.floor)
    designer_to_compare = designer_to_compare.groupby(['EmployeeNumber', 'LastFirst', 'Job Punched', 'Job Description Punch']).agg({'Total Cost': 'sum', 'Hours':'sum'}).reset_index()
    hourly_to_compare[['EmployeeNumber', 'Job Punched']] = hourly_to_compare[['EmployeeNumber', 'Job Punched']].astype(float).astype(int)
    designer_to_compare[['EmployeeNumber', 'Job Punched']] = designer_to_compare[['EmployeeNumber', 'Job Punched']].astype(int)
    designer_to_compare[['Designer Hours', 'Designer Total Cost']] = designer_to_compare[['Hours', 'Total Cost']].astype(float).round(4)
    designer_to_compare['Designer Total Cost'] = designer_to_compare['Designer Total Cost'].apply(math.floor)
    mergehourly = pd.merge(hours_journal, hourly_to_compare, on=['EmployeeNumber',  'Job Punched'], how='left', validate='m:m')
    mergehourly['Hours Difference'] = mergehourly['HoursJournal Hours'] - mergehourly['Hours']
    hourliesmistakes = mergehourly[(mergehourly['Hours Difference'] != 0) & (~mergehourly['Hours'].isna()) & (~mergehourly['Job Punched'] == 1243)]
    if not hourliesmistakes.empty:
        export_path = os.path.join(os.path.dirname(file_path), 'Validation.DesignManager.UnmatchedRows.csv')
        hourliesmistakes.to_csv(export_path, index=False)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, 'Missing Employee Information', "The following employee(s) don't have the same information for the jobs listed in the hours journal and on the Smart Pay import. Please check Design Manager to make sure they imported correctly or if there are any other issues before importing the data into Smart Pay.")
        raise ValueError(f"Unmatched Hourly rows found:\n{hourliesmistakes}")
    mergehourly = mergehourly[['EmployeeNumber', 'Job Punched', 'HoursJournal Hours', 'HoursJournal Total Cost']]
    mergedesigners = pd.merge(mergehourly, designer_to_compare, on=['EmployeeNumber', 'Job Punched'], how='left', validate='m:m')
    
    print(mergehourly)
    # Check for unmatched rows in Total Cost
    mergedesigners['Hours Difference'] = mergedesigners['HoursJournal Total Cost'] - mergedesigners['Designer Total Cost']
    unmatched_rows = mergedesigners[(mergedesigners['Hours Difference']!= 0) & (~mergedesigners['Designer Total Cost'].isna())]
    if not unmatched_rows.empty:
        export_path = os.path.join(os.path.dirname(file_path), 'Validation.DesignManager.UnmatchedRows.csv')
        unmatched_rows.to_csv(export_path, index=False)
        local_path = os.path.dirname(os.path.abspath(export_path))
        ssdemail.send_email(local_path, os.path.basename(export_path), email_address, 'Missing Employee Information', "The following employee(s) don't have the same information for the jobs listed in the hours journal and on the Smart Pay import. Please look into and fix before importing the data into Smart Pay.")

    return hours_journal

def pushup_data(start_date, end_date):
    folder_name = 'SSD Payroll' + ' ' + pd.Timestamp.now().strftime('%m/%d/%Y %H:%M')
    parent_folder = 'SSD Payroll Files'
    gdrive.create_folder_in_parent(folder_name, parent_folder)
    gdrive.upload_folder_to_google_drive('Payroll\\Input', folder_name)
    gdrive.upload_file_to_google_drive('Payroll\\Generated\\FingercheckTimesheet.SmartPay.csv', folder_name)
    start_month = pd.to_datetime(start_date).strftime('%m_%Y')
    end_month = pd.to_datetime(end_date).strftime('%m_%Y')
    generated_folder = 'Payroll\\Generated'
    for file_name in os.listdir(generated_folder):
        if start_month in file_name or end_month in file_name:
            gdrive.upload_file_to_google_drive(os.path.join(generated_folder, file_name), folder_name)


# Employee hours report generation and email sending
def generate_and_send_employee_hours_report(start_date, end_date, email_address):
    """
    Generates an employee hours report for the given date range and emails it to the payroll recipients.
    """
    import requests
    import pandas as pd
    from datetime import datetime
    from openpyxl import Workbook
    from openpyxl.worksheet.table import Table, TableStyleInfo
    from openpyxl.styles import Font, Border, Side
    import os
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.base import MIMEBase
    from email.mime.text import MIMEText
    from email import encoders

    # Fingercheck API configuration
    API_BASE_URL = "https://developer.fingercheck.com/api/v1/"
    headers = {
        "apikey": "bb6b7bcf-0742-4de4-96a9-88b5f50d3b4a",
        "clientsecretkey": "cb6fffb7-235c-4a09-b950-2c882a7a5877"
    }

    def fetch_employee_hours(start_date, end_date):
        url = API_BASE_URL + "Reports/GetAllTimeCardsForDateRange"
        params = {
            "startDate": start_date,
            "endDate": end_date,
        }
        response = requests.get(url, params=params, headers=headers, verify=False)
        response.raise_for_status()
        return response.json()

    def process_employee_hours(data):
        if not data:
            return pd.DataFrame(), {}

        try:
            df = pd.DataFrame(data)
            non_billable_jobs = ['Lunch Break', 'Holiday Pay', 'PTO']

            def is_billable(row):
                return row['JobDescriptionPunch'] not in non_billable_jobs and row['FirstName'] not in row['JobDescriptionPunch']

            df['JobDescriptionPunch'] = df['JobDescriptionPunch'].fillna('')
            df['TaskDescriptionPunch'] = df['TaskDescriptionPunch'].fillna('')

            # Remove entries with null TimeIn or TimeOut
            df = df.dropna(subset=['TimeIn', 'TimeOut'])

            df['hours'] = (pd.to_datetime(df['TimeOut']) - pd.to_datetime(df['TimeIn'])).dt.total_seconds() / 3600
            df['billable'] = df.apply(is_billable, axis=1)

            # Calculate lunch break hours
            df['lunch_break'] = df.apply(lambda row: row['hours'] if row['JobDescriptionPunch'].lower() == 'lunch break' else 0, axis=1)

            # Group by employee name and number
            grouped = df.groupby(['EmployeeNumber', 'FirstLast'])

            # Aggregate total hours
            total_hours = grouped['hours'].sum()

            # Aggregate lunch hours
            lunch_break_time = grouped['lunch_break'].sum()

            # Aggregate billable hours
            billable_hours = grouped.apply(lambda x: (x['billable'] * x['hours']).sum(), include_groups=False)

            # Calculate task hours for each employee
            task_hours = {}
            all_tasks = set()

            # Get all unique tasks that have values
            for _, row in df.iterrows():
                if row['TaskDescriptionPunch'] and row['TaskDescriptionPunch'].strip():
                    all_tasks.add(row['TaskDescriptionPunch'].strip())

            # Calculate hours per task per employee
            for emp_num, emp_name in df[['EmployeeNumber', 'FirstLast']].drop_duplicates().values:
                employee_data = df[(df['EmployeeNumber'] == emp_num) & (df['FirstLast'] == emp_name)]
                task_hours[(emp_num, emp_name)] = {}
                for task in all_tasks:
                    task_data = employee_data[employee_data['TaskDescriptionPunch'] == task]
                    task_hours[(emp_num, emp_name)][task] = task_data['hours'].sum()

            # Combine all aggregated data into a single DataFrame
            grouped_df = pd.DataFrame({
                'EmployeeNumber': total_hours.index.get_level_values(0),
                'FirstLast': total_hours.index.get_level_values(1),
                'hours': total_hours.values,
                'billable': billable_hours.values,
                'lunch_break': lunch_break_time.values,
            })

            grouped_df['non_billable'] = grouped_df['hours'] - grouped_df['billable']
            grouped_df['billable_percent'] = grouped_df['billable'] / grouped_df['hours']

            return grouped_df, task_hours

        except Exception as e:
            print(f"Error processing employee hours: {e}")
            print(f"Error occurred at: {e.__traceback__.tb_lineno}")
            return pd.DataFrame(), {}
        


    def generate_excel_report(data, raw_data, task_hours):
        try:
            wb = Workbook()
            ws_summary = wb.active
            ws_summary.title = "Employee Hours Report"

            # Get all unique tasks for column headers
            all_tasks = set()
            for employee_tasks in task_hours.values():
                all_tasks.update(employee_tasks.keys())
            all_tasks = sorted(list(all_tasks))  # Sort for consistent ordering

           


            # Create headers with task columns
            headers = [
                "Employee", "Total Hours", "Billable Hours", "Non-billable Hours",
                "Billable Percentage", "Lunch Break", "SSD Profits"
            ]
            for task in all_tasks:
                headers.append(f"{task}")
            ws_summary.append(headers)

            # Sort data alphabetically by employee name
            sorted_data = data.sort_values(by=["FirstLast"])

            for _, row in sorted_data.iterrows():
                if pd.notnull(row['hours']) and round(row['hours'], 2) != round(row['non_billable'], 2):
                    employee_name = row['FirstLast']
                    row_data = [
                        employee_name,
                        row['hours'],
                        row['billable'],
                        row['non_billable'],
                        row['billable_percent'],
                        row['lunch_break'],
                        row['SSD_Profits']
                    ]
                    for task in all_tasks:
                        task_hours_for_employee = task_hours.get(employee_name, {}).get(task, 0)
                        row_data.append(task_hours_for_employee)
                    ws_summary.append(row_data)

            for column in ws_summary.columns:
                max_length = 0
                column = list(column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_summary.column_dimensions[column[0].column_letter].width = adjusted_width

            # Create a table for the summary sheet
            if len(all_tasks) > 0:
                last_column_letter = chr(ord('G') + len(all_tasks))  # F + number of task columns
            else:
                last_column_letter = 'G'  # Default to F if no tasks
            tab = Table(displayName="EmployeeHoursTable", ref=f"A1:{last_column_letter}{len(ws_summary['A'])}")      
            style = TableStyleInfo(name="TableStyleLight2", showFirstColumn=False,
                                showLastColumn=False, showRowStripes=True)
            tab.tableStyleInfo = style
            ws_summary.add_table(tab)

            # Add total row
            total_row = len(ws_summary["A"]) + 1
            ws_summary[f'A{total_row}'] = "Total"
            ws_summary[f'B{total_row}'] = f"=SUBTOTAL(109,B2:B{total_row-1})"
            ws_summary[f'C{total_row}'] = f"=SUBTOTAL(109,C2:C{total_row-1})"
            ws_summary[f'D{total_row}'] = f"=SUBTOTAL(109,D2:D{total_row-1})"
            ws_summary[f'E{total_row}'] = f"=AVERAGE(E2:E{total_row-1})"
            ws_summary[f'F{total_row}'] = f"=SUBTOTAL(109,F2:F{total_row-1})"
            # Add totals for task columns
            for i, task in enumerate(all_tasks):
                col_letter = chr(ord('G') + i)  # Start from column G for tasks
                ws_summary[f'{col_letter}{total_row}'] = f"=SUBTOTAL(109,{col_letter}2:{col_letter}{total_row-1})"

            # Apply bold and dark blue bottom border to the total row
            bold_font = Font(bold=True)
            dark_blue_border = Border(bottom=Side(style='thin', color='366092'))

            # Apply formatting to all columns including task columns
            for i in range(len(headers)):
                col_letter = chr(ord('A') + i)
                cell = ws_summary[f'{col_letter}{total_row}']
                cell.font = bold_font
                cell.border = dark_blue_border

            # Set font color to navy for all text
            navy_font = Font(color='244062')
            for row in ws_summary.iter_rows(min_row=1, max_row=total_row, min_col=1, max_col=len(headers)):
                for cell in row:
                    cell.font = navy_font


            # Set number format for columns (original columns + task columns)
            numeric_columns = ['B', 'C', 'D', 'F']  # Original numeric columns
            for i, task in enumerate(all_tasks):
                numeric_columns.append(chr(ord('G') + i))  # Add task columns

            for col in numeric_columns:
                for cell in ws_summary[col]:
                    if cell.row != 1:
                        cell.number_format = '#,##0.00;-#,##0.00;-'

            for cell in ws_summary['E']:
                cell.number_format = '0.00%'

            # Format SSD Profits column as currency and set negative values to red
            for cell in ws_summary['G']:
                if cell.row != 1:
                    cell.number_format = '$#,##0.00;[Red]-$#,##0.00;-$'
                    try:
                        if cell.value is not None and isinstance(cell.value, (int, float)) and cell.value < 0:
                            cell.font = Font(color='FF0000')  # Red for negative
                    except Exception:
                        pass

            ws_details = wb.create_sheet(title="Clock In-Out Details")
            headers = ["Employee", "Date", "Clock In", "Clock Out", "Job Description", "Task Description"]
            ws_details.append(headers)

            raw_df = pd.DataFrame(raw_data)
            non_billable_employees = data[(data['billable_percent'] == 0)]['FirstLast'].unique()

            for employee in non_billable_employees:
                employee_data = raw_df[raw_df['FirstLast'] == employee]
                for _, row in employee_data.iterrows():
                    # Add null checks before formatting datetime values
                    try:
                        if pd.notnull(row['TimeIn']) and pd.notnull(row['TimeOut']):
                            time_in_dt = pd.to_datetime(row['TimeIn'])
                            time_out_dt = pd.to_datetime(row['TimeOut'])
                            
                            date = time_in_dt.strftime('%m/%d/%Y')
                            clock_in = time_in_dt.strftime('%I:%M %p')
                            clock_out = time_out_dt.strftime('%I:%M %p')
                            job_description = row['JobDescriptionPunch'] if pd.notnull(row['JobDescriptionPunch']) else ''
                            task_description = row['TaskDescriptionPunch'] if pd.notnull(row['TaskDescriptionPunch']) else ''
                            
                            ws_details.append([employee, date, clock_in, clock_out, job_description, task_description])
                        else:
                            # Handle case where TimeIn or TimeOut is null
                            print(f"Skipping row for {employee} due to null TimeIn/TimeOut values")
                            continue
                    except Exception as e:
                        print(f"Error processing row for {employee}: {e}")
                        continue
                        
                ws_details.append(["", "", "", "", "", ""])  # Add a blank row after each employee's data
                ws_details.append(["", "", "", "", "", ""])

            for column in ws_details.columns:
                max_length = 0
                column = list(column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_details.column_dimensions[column[0].column_letter].width = adjusted_width
                
            # Only create table if there are data rows (more than just header)
            if len(ws_details['A']) > 1:
                tab = Table(displayName="ClockInTable", ref=f"A1:F{len(ws_details['A'])}")      
                style = TableStyleInfo(name="TableStyleLight2", showFirstColumn=False,
                                    showLastColumn=False, showRowStripes=True)
                tab.tableStyleInfo = style
                ws_details.add_table(tab)
            
            # Apply navy font color and red text for late clock-ins
            navy_font = Font(color='244062')
            red_font = Font(color='FF0000')
            for row in ws_details.iter_rows(min_row=2, min_col=1, max_col=6):
                for cell in row:
                    if cell.value:  # Only apply formatting if cell has a value
                        cell.font = navy_font
                        
                # Check for late clock-ins with additional null checks
                if row[0].value and row[1].value and row[2].value:  # Employee, Date, Clock In exist
                    try:
                        clock_in_time = pd.to_datetime(row[2].value, format='%I:%M %p')
                        employee = row[0].value
                        date = row[1].value
                        
                        # Check if this is the first clock in of the day for this employee
                        employee_data = raw_df[(raw_df['FirstLast'] == employee) & 
                                            (pd.to_datetime(raw_df['TimeIn']).dt.strftime('%m/%d/%Y') == date)]
                        
                        if not employee_data.empty:
                            first_clock_in_time = pd.to_datetime(employee_data['TimeIn'].min()).strftime('%I:%M %p')
                            if (clock_in_time.strftime('%I:%M %p') == first_clock_in_time and 
                                clock_in_time.time() > pd.to_datetime('10:00 AM').time()):
                                row[2].font = red_font
                    except Exception as e:
                        print(f"Error checking late clock-in for {employee}: {e}")
                        continue

            # Create a sheet for 0% billable employees
            ws_non_billable = wb.create_sheet(title="Non-billable Employees")

            headers = [
                "Employee", "Hours", "Lunch Break"
            ]
            ws_non_billable.append(headers)

            for _, row in data.iterrows():
                if pd.notnull(row['hours']) and row['hours'] > 0 and row['billable_percent'] == 0 :
                    ws_non_billable.append([
                        row['FirstLast'],
                        row['hours'],
                        row['lunch_break']
                    ])

            for column in ws_non_billable.columns:
                max_length = 0
                column = list(column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                ws_non_billable.column_dimensions[column[0].column_letter].width = adjusted_width

            # Only create table if there are data rows (more than just header)
            if len(ws_non_billable['A']) > 1:
                tab = Table(displayName="NonBillableTable", ref=f"A1:C{len(ws_non_billable['A'])}")
                style = TableStyleInfo(name="TableStyleLight2", showFirstColumn=False,
                                    showLastColumn=False, showRowStripes=True)
                tab.tableStyleInfo = style
                ws_non_billable.add_table(tab)

            # Set number format for columns in non-billable sheet
            for col in ['B', 'C']:
                for cell in ws_non_billable[col]:
                    if cell.row != 1:
                        cell.number_format = '#,##0.00;-#,##0.00;-'

            for row in ws_non_billable.iter_rows(min_row=1, max_row=len(ws_non_billable['A']), min_col=1, max_col=3):
                for cell in row:
                    if cell.value:  # Only apply formatting if cell has a value
                        cell.font = navy_font

            # Use /tmp directory in Lambda for temporary files
            filename = os.path.join(os.getcwd(), "employee_hours_report.xlsx")
            wb.save(filename)
            return filename

        except Exception as e:
            print(f"Error generating Excel report: {e}")
            print(f"Error occurred at: {e.__traceback__.tb_lineno}")
            import traceback
            traceback.print_exc()  # This will give you a full stack trace
            return None

    def send_email(filename):
        if not filename:
            print("No file to send.")
            return

        try:
            sender_email = 'cbarenholtz@proactovate.com'
            sender_password = 'szgf ftht vplk bzre'
            receiver_email = email_address
                       
            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = receiver_email
            message["Subject"] = f"Weekly Employee Hours Report - {datetime.now().strftime('%Y-%m-%d')}"

            body = "Please find attached the weekly employee hours report."
            message.attach(MIMEText(body, "plain"))

            with open(filename, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename= employee_hours_report.xlsx",
                )

            message.attach(part)

            try:
                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, receiver_email, message.as_string())
                    print("Email sent successfully!")
            except smtplib.SMTPException as e:
                print(f"Error sending email: {e}")
                
        except Exception as e:
            print(f"Error sending email: {e}")



    raw_data = fetch_employee_hours(start_date, end_date)
    if raw_data:
        processed_data, task_hours = process_employee_hours(raw_data)
        # Get SSD Profits data
        ssd_profits_df = get_ssd_profits_from_hours_journal()
        if not processed_data.empty:
            # Load Employee Info and exclude designers
            employee_info = pd.read_csv('Payroll\\Input\\EmployeeInfo.csv', dtype=str, keep_default_na=False)
            designer_numbers = employee_info[employee_info['TYPE'].str.strip().str.lower() == 'designer']['EMPLOYEE CODE:'].astype(str).tolist()
            # Exclude designers from processed_data
            processed_data = processed_data[~processed_data['EmployeeNumber'].astype(str).isin(designer_numbers)]
            # Also exclude designers from raw_data
            raw_data_filtered = [row for row in raw_data if str(row.get('EmployeeNumber', '')) not in designer_numbers]
            # Merge SSD Profits into processed_data
            processed_data['EmployeeNumber'] = processed_data['EmployeeNumber'].astype(str)
            ssd_profits_df['EmployeeNumber'] = ssd_profits_df['EmployeeNumber'].astype(str)
            if 'EmployeeNumber' in processed_data.columns:
                merged_data = pd.merge(
                    processed_data,
                    ssd_profits_df,
                    on='EmployeeNumber',
                    how='left'
                )
            else:
                merged_data = processed_data.copy()
            # If SSD_Profits column not present, fill with 0
            if 'SSD_Profits' not in merged_data.columns:
                merged_data['SSD_Profits'] = 0.0
            filename = generate_excel_report(merged_data, raw_data_filtered, task_hours)
            if filename:
                ssdemail.send_email(
                    local_path=os.path.dirname(os.path.abspath(filename)),
                    file_name=os.path.basename(filename),
                    email_address=email_address,
                    email_subject="Employee Hours Report",
                    body_text="Attached is the employee hours report for the pay period."
                )
                return merged_data
            else:
                print("Failed to generate report file.")
                return None
        else:
            print("No data to process after filtering.")
            return None
    else:
        print("Failed to fetch data from Fingercheck API.")
        return None

def show_employee_selection_dialog(employee_data):
    """
    Shows a tkinter dialog with checkboxes for each employee, displaying their name and billable %.
    Returns a list of dicts: [{'name': ..., 'email': ..., 'billable_percent': ...}, ...]
    """
    from tkinter import Checkbutton, IntVar, Button, Label, Frame, Canvas, Scrollbar, VERTICAL, RIGHT, LEFT, Y, BOTH, NW

    employee_info = pd.read_csv('Payroll\\Input\\EmployeeInfo.csv', dtype=str, keep_default_na=False)
    email_map = {}
    for _, row in employee_info.iterrows():
        emp_code = str(row['EMPLOYEE CODE:']).strip()
        emp_email = str(row['EMPLOYEE EMAIL']).strip()
        if emp_email:
            email_map[emp_code] = emp_email

    employees = []
    for _, row in employee_data.sort_values('FirstLast').iterrows():
        emp_num = str(row['EmployeeNumber']).strip()
        if emp_num in email_map:
            billable_pct = row.get('billable_percent', 0)
            if pd.notnull(billable_pct):
                employees.append({
                    'name': row['FirstLast'],
                    'email': email_map[emp_num],
                    'billable_percent': billable_pct
                })

    if not employees:
        print("No employees with email addresses found in report data.")
        return []

    selected = []

    dialog = Tk()
    dialog.title("Select Employees to Send Productivity Report")
    dialog.geometry("500x500")
    dialog.attributes('-topmost', True)
    dialog.after(100, lambda: dialog.attributes('-topmost', False))
    dialog.focus_force()

    Label(dialog, text="Select employees to email their billable percentage:", font=("Arial", 10, "bold")).pack(pady=5)

    btn_frame = Frame(dialog)
    btn_frame.pack(fill='x', padx=10)

    check_vars = []

    def select_all():
        for var in check_vars:
            var.set(1)

    def deselect_all():
        for var in check_vars:
            var.set(0)

    Button(btn_frame, text="Select All", command=select_all).pack(side=LEFT, padx=5)
    Button(btn_frame, text="Deselect All", command=deselect_all).pack(side=LEFT, padx=5)

    canvas_frame = Frame(dialog)
    canvas_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)

    canvas = Canvas(canvas_frame)
    scrollbar = Scrollbar(canvas_frame, orient=VERTICAL, command=canvas.yview)
    scroll_frame = Frame(canvas)

    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scroll_frame, anchor=NW)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side=LEFT, fill=BOTH, expand=True)
    scrollbar.pack(side=RIGHT, fill=Y)

    for emp in employees:
        var = IntVar(value=1)
        check_vars.append(var)
        pct_display = f"{emp['billable_percent']:.0%}" if isinstance(emp['billable_percent'], float) else str(emp['billable_percent'])
        Checkbutton(scroll_frame, text=f"{emp['name']}  —  {pct_display}  ({emp['email']})", variable=var, anchor='w').pack(fill='x', padx=5, pady=1)

    def on_send():
        for i, emp in enumerate(employees):
            if check_vars[i].get() == 1:
                selected.append(emp)
        dialog.destroy()

    def on_cancel():
        dialog.destroy()

    bottom_frame = Frame(dialog)
    bottom_frame.pack(fill='x', padx=10, pady=10)
    Button(bottom_frame, text="Send", command=on_send, bg="#4CAF50", fg="white", width=10).pack(side=LEFT, padx=5)
    Button(bottom_frame, text="Cancel", command=on_cancel, width=10).pack(side=LEFT, padx=5)

    dialog.protocol("WM_DELETE_WINDOW", on_cancel)
    dialog.mainloop()
    return selected


def send_individual_productivity_emails(selected_employees, start_date, end_date):
    """
    Sends each selected employee an email with their billable percentage.
    """
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    sender_email = 'verifytimesheet@gmail.com'
    sender_password = 'cuxh yyew qwsr abgd'

    for emp in selected_employees:
        try:
            pct_display = f"{emp['billable_percent']:.0%}" if isinstance(emp['billable_percent'], float) else str(emp['billable_percent'])

            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = emp['email']
            message["Subject"] = f"Your Productivity Report — {start_date} to {end_date}"

            body = f"""<html><body>
<p>Hi {emp['name'].split()[0]},</p>
<p>Here is your productivity summary for the period <b>{start_date}</b> to <b>{end_date}</b>:</p>
<table style="border-collapse:collapse; margin:10px 0;">
  <tr style="background-color:#244062; color:white;">
    <th style="padding:8px 16px; text-align:left;">Productivity Percentage:</th>
    <th style="padding:8px 16px; text-align:left;">{pct_display}</th>
  </tr>
</table>
<p>If you have any questions, please reach out to your manager.</p>
<p>Thank you,<br>Susan Strauss Design</p>
</body></html>"""

            message.attach(MIMEText(body, "html"))

            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(message)
            print(f"Productivity email sent to {emp['name']} ({emp['email']})")

        except Exception as e:
            print(f"Error sending email to {emp['name']} ({emp['email']}): {e}")


def time_prompt():
    root = Tk()
    root.withdraw()
    proper_title = "Filter Dates for Fingercheck Timesheet"
    
    while True:
        selected_start_date = simpledialog.askstring(proper_title, "Please enter a start date to filter the timesheet with (MM/DD/YYYY): ")
        selected_end_date = simpledialog.askstring(proper_title, "Please enter an end date to filter the timesheet with (MM/DD/YYYY): ")
        confirm_time = mb.askyesno("Confirm Filter Dates", f"You have chosen to filter the timesheet from {selected_start_date} to {selected_end_date}. Is this correct?")
        
        if confirm_time:
            num_days = (pd.to_datetime(selected_end_date) - pd.to_datetime(selected_start_date)).days + 1
            if num_days == 14:
                break
            else:
                mb.showerror("Error", "The start and end date range must be exactly 14 days.")
    
    root.destroy()
    return selected_start_date, selected_end_date

def get_reimbursements_for_smartpay():
    """Fetch reimbursements with 'To be added to Payroll' status"""
    import requests
    import pandas as pd
    import json
    
    api_token = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjQ4NDY0NDg5OCwiYWFpIjoxMSwidWlkIjo3MzA4Njk1NiwiaWFkIjoiMjAyNS0wMy0xMlQxNTo0OTowNC4wMDBaIiwicGVyIjoibWU6d3JpdGUiLCJhY3RpZCI6MjgzOTI2NTQsInJnbiI6InVzZTEifQ.2cDWtKufs8RKVuItXdBs6a3L08esY7W-WEKFvPUEUFU"
    board_id = "9406137890"  # Reimbursement Form board ID from URL
    api_url = "https://api.monday.com/v2"
    
    headers = {"Authorization": api_token, "Content-Type": "application/json"}
    
    query = """
    query ($board_id: [ID!]) {
        boards(ids: $board_id) {
            columns { id title type }
            items_page {
                items {
                    id name
                    column_values { id text value type }
                    group { title }
                }
            }
        }
    }
    """
    
    try:
        response = requests.post(api_url, json={"query": query, "variables": {"board_id": [board_id]}}, headers=headers)
        response.raise_for_status()
        result = response.json()
        
        if 'errors' in result:
            print(f"Monday API Error: {result['errors']}")
            return None
        
        board_data = result['data']['boards'][0]
        columns = {col['id']: {'title': col['title'].lower(), 'type': col['type']} for col in board_data['columns']}
        items = board_data['items_page']['items']
        
        print(f"\nFound {len(items)} total reimbursement items")
        
        reimbursements = []
        
        for item in items:
            item_data = {
                'Employee Name': item['name'],
                'Status': '',
                'Project Name': '',
                'Date of Purchase': '',
                'Description': '',
                'Amount': ''
            }
            
            for column in item['column_values']:
                col_id = column['id']
                col_info = columns.get(col_id, {})
                title = col_info.get('title', '').lower()
                text = column['text']
                value = column['value']
                
                if 'status' in title:
                    item_data['Status'] = text.strip() if text else ''
                elif 'project name' in title:
                    item_data['Project Name'] = text.strip() if text else ''
                elif 'date of purchase' in title:
                    if text:
                        item_data['Date of Purchase'] = text.strip()
                    elif value:
                        try:
                            date_obj = json.loads(value)
                            if isinstance(date_obj, dict) and 'date' in date_obj:
                                item_data['Date of Purchase'] = date_obj['date']
                        except:
                            pass
                elif 'description of purchase' in title:
                    item_data['Description'] = text.strip() if text else ''
                elif 'amount spent' in title:
                    item_data['Amount'] = text.strip() if text else ''
            
            # Only include if status is "To be added to Payroll"
            if 'to be added to payroll' in item_data['Status'].lower():
                print(f"PAYROLL REIMBURSEMENT: {item_data['Employee Name']} - ${item_data['Amount']}")
                reimbursements.append(item_data)
        
        if reimbursements:
            df = pd.DataFrame(reimbursements)
            
            # Format date to MM/DD/YYYY
            def format_date(date_str):
                if not date_str or pd.isna(date_str):
                    return ''
                try:
                    from datetime import datetime
                    date_obj = datetime.strptime(str(date_str), '%Y-%m-%d')
                    return date_obj.strftime('%m/%d/%Y')
                except:
                    try:
                        date_obj = datetime.strptime(str(date_str), '%m/%d/%Y')
                        return date_obj.strftime('%m/%d/%Y')
                    except:
                        return str(date_str)
            
            df['Date of Purchase'] = df['Date of Purchase'].apply(format_date)
            
            # Replace NaN with blank
            df = df.fillna('')
            df = df.replace('nan', '')
            df = df.replace('NaN', '')
            
            csv_path = 'Payroll\\Generated\\Reimbursements.csv'
            df.to_csv(csv_path, index=False)
            print(f"\nFound {len(df)} reimbursements to add to payroll")
            return csv_path
        
        print("No reimbursements to add to payroll")
        return None
        
    except Exception as e:
        print(f"Error fetching reimbursements: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_approved_pto_requests_for_smartpay(selected_end_date):
    """Fetch approved PTO that ends on or before the pay period end date"""
    import requests
    import pandas as pd
    import json
    from datetime import datetime
    
    api_token = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjQ4NDY0NDg5OCwiYWFpIjoxMSwidWlkIjo3MzA4Njk1NiwiaWFkIjoiMjAyNS0wMy0xMlQxNTo0OTowNC4wMDBaIiwicGVyIjoibWU6d3JpdGUiLCJhY3RpZCI6MjgzOTI2NTQsInJnbiI6InVzZTEifQ.2cDWtKufs8RKVuItXdBs6a3L08esY7W-WEKFvPUEUFU"
    board_id = "8633031987"  
    api_url = "https://api.monday.com/v2"
    
    headers = {"Authorization": api_token, "Content-Type": "application/json"}
    
    query = """
    query ($board_id: [ID!]) {
        boards(ids: $board_id) {
            columns { id title type }
            items_page {
                items {
                    id name
                    column_values { id text value type }
                    group { title }
                }
            }
        }
    }
    """
    
    try:
        response = requests.post(api_url, json={"query": query, "variables": {"board_id": [board_id]}}, headers=headers)
        response.raise_for_status()
        result = response.json()
        
        if 'errors' in result:
            print(f"Monday API Error: {result['errors']}")
            return None
        
        board_data = result['data']['boards'][0]
        columns = {col['id']: {'title': col['title'].lower(), 'type': col['type']} for col in board_data['columns']}
        items = board_data['items_page']['items']
        
        print(f"\nFound {len(items)} total items in Monday board")
        
        # Convert pay period end date to datetime for comparison
        pay_period_end = pd.to_datetime(selected_end_date)
        
        approved_pto = []
        
        for item in items:
            # Only get items in "Approved" group
            if not item['group'] or item['group']['title'].lower() != 'approved':
                continue
            
            item_data = {
                'Employee Name': item['name'],
                'Status': '',
                'Start Date': '',
                'End Date': '',
                'Amount of PTO Hours': '',
                'Request Details': ''
            }
            
            for column in item['column_values']:
                col_id = column['id']
                col_info = columns.get(col_id, {})
                title = col_info.get('title', '').lower()
                col_type = col_info.get('type', '')
                text = column['text']
                value = column['value']
                
                if 'status' in title:
                    item_data['Status'] = text.strip() if text else ''
                    
                # Handle timeline column (contains both start and end dates)
                elif col_type == 'timeline' or 'time off dates' in title:
                    if value:
                        try:
                            date_obj = json.loads(value)
                            if isinstance(date_obj, dict):
                                if 'from' in date_obj and date_obj['from']:
                                    item_data['Start Date'] = date_obj['from']
                                if 'to' in date_obj and date_obj['to']:
                                    item_data['End Date'] = date_obj['to']
                        except:
                            pass
                    # Also try text format if available
                    if text and ' - ' in text:
                        dates = text.split(' - ')
                        if len(dates) == 2:
                            if not item_data['Start Date']:
                                item_data['Start Date'] = dates[0].strip()
                            if not item_data['End Date']:
                                item_data['End Date'] = dates[1].strip()
                                
                elif 'start date' in title:
                    if text:
                        item_data['Start Date'] = text.strip()
                    elif value:
                        try:
                            date_obj = json.loads(value)
                            if isinstance(date_obj, dict) and 'date' in date_obj:
                                item_data['Start Date'] = date_obj['date']
                        except:
                            pass
                            
                elif 'end date' in title:
                    if text:
                        item_data['End Date'] = text.strip()
                    elif value:
                        try:
                            date_obj = json.loads(value)
                            if isinstance(date_obj, dict) and 'date' in date_obj:
                                item_data['End Date'] = date_obj['date']
                        except:
                            pass
                            
                elif 'amount of pto hours' in title:
                    item_data['Amount of PTO Hours'] = text.strip() if text else ''

                elif col_id == 'color_mknsqzy1' or 'request details' in title:
                    item_data['Request Details'] = text.strip() if text else ''
            
            # Only include if status is "Approved" AND end date is on or before pay period end
            if item_data['Status'].lower() == 'approved' and item_data['End Date']:
                try:
                    pto_end_date = pd.to_datetime(item_data['End Date'])
                    if pto_end_date <= pay_period_end:
                        print(f"APPROVED: {item_data['Employee Name']} - {item_data['Start Date']} to {item_data['End Date']}")
                        approved_pto.append(item_data)
                    else:
                        print(f"SKIPPED (ends after pay period): {item_data['Employee Name']} - ends {item_data['End Date']}")
                except:
                    print(f"SKIPPED (invalid date): {item_data['Employee Name']}")
                    pass
        
        if approved_pto:
            df = pd.DataFrame(approved_pto)
            
            # Convert dates to MM/DD/YYYY format
            def format_date(date_str):
                if not date_str or pd.isna(date_str):
                    return ''
                try:
                    # Try parsing YYYY-MM-DD format
                    date_obj = datetime.strptime(str(date_str), '%Y-%m-%d')
                    return date_obj.strftime('%m/%d/%Y')
                except:
                    try:
                        # Try parsing if already in MM/DD/YYYY
                        date_obj = datetime.strptime(str(date_str), '%m/%d/%Y')
                        return date_obj.strftime('%m/%d/%Y')
                    except:
                        # Return as is if can't parse
                        return str(date_str)
            
            df['Start Date'] = df['Start Date'].apply(format_date)
            df['End Date'] = df['End Date'].apply(format_date)
            
            # Replace NaN and empty strings with blank in all columns
            df = df.fillna('')
            df = df.replace('nan', '')
            df = df.replace('NaN', '')
            
            csv_path = 'Payroll\\Generated\\ApprovedPTO.csv'
            df.to_csv(csv_path, index=False)
            print(f"\nFound {len(df)} approved PTO requests ending on or before {selected_end_date}")
            return csv_path
        
        print(f"No approved PTO requests found ending on or before {selected_end_date}")
        return None
        
    except Exception as e:
        print(f"Error fetching PTO: {e}")
        import traceback
        traceback.print_exc()
        return None

def update_rendering_package_from_monday(debug=False):
    """
    Fetch active rendering package projects from Monday.com and update RenderingPackage.csv
    """
    import requests
    import pandas as pd
    
    # Monday.com API configuration
    api_token = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjQ4NDY0NDg5OCwiYWFpIjoxMSwidWlkIjo3MzA4Njk1NiwiaWFkIjoiMjAyNS0wMy0xMlQxNTo0OTowNC4wMDBaIiwicGVyIjoibWU6d3JpdGUiLCJhY3RpZCI6MjgzOTI2NTQsInJnbiI6InVzZTEifQ.2cDWtKufs8RKVuItXdBs6a3L08esY7W-WEKFvPUEUFU"
    board_id = "9161202613"  # Update this with your Rendering Packages board ID
    api_url = "https://api.monday.com/v2"
    
    headers = {
        "Authorization": api_token,
        "Content-Type": "application/json"
    }
    
    # GraphQL query to get board items with column definitions
    query = """
    query ($board_id: [ID!]) {
        boards(ids: $board_id) {
            columns {
                id
                title
                type
            }
            items_page {
                items {
                    id
                    name
                    column_values {
                        id
                        text
                        value
                    }
                    group {
                        title
                    }
                }
            }
        }
    }
    """
    
    variables = {
        "board_id": [board_id]
    }
    
    data = {
        "query": query,
        "variables": variables
    }
    
    try:
        response = requests.post(api_url, json=data, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        if 'errors' in result:
            print(f"Monday API Error: {result['errors']}")
            return False
        
        board_data = result['data']['boards'][0]
        columns = {col['id']: col['title'] for col in board_data['columns']}
        items = board_data['items_page']['items']
        
        # Process items to extract active rendering packages
        active_packages = []
        
        for item in items:
            # Check if item is in "Active" group or has active status
            is_active = False
            item_data = {
                'Project': item['name'],
                'ClientCode': '',
                'Status': '',
                'Group': item['group']['title'] if item['group'] else None
            }
            
            # Process column values
            for column in item['column_values']:
                column_id = column['id']
                title = columns.get(column_id, column_id)
                text = column['text'] or ''
                
                # Map Monday.com columns to our data structure
                if 'client code' in title.lower():
                    item_data['ClientCode'] = text.strip()
                elif 'status' in title.lower():
                    item_data['Status'] = text.strip()
            
            # Determine if project is active
            # Active if: in "Active" group OR status contains "In Progress" OR status is "Paid"
            if (item_data['Group'] and 'active' in item_data['Group'].lower()) or \
               ('in progress' in item_data['Status'].lower()) or \
               ('paid' in item_data['Status'].lower()):
                is_active = True
            
            # Only include active projects with valid client codes
            if is_active and item_data['ClientCode'] and item_data['ClientCode'].isdigit():
                active_packages.append({
                    'JobCode': item_data['ClientCode'],
                    'ProjectName': item_data['Project'],
                    'Status': item_data['Status']
                })
        
        # Create DataFrame and save to CSV
        if active_packages:
            df = pd.DataFrame(active_packages)
            # Remove duplicates based on JobCode
            df = df.drop_duplicates(subset=['JobCode'])
            # Sort by JobCode for consistency
            df = df.sort_values('JobCode')
            
            # Save to RenderingPackage.csv
            csv_path = 'Payroll\\Input\\RenderingPackage.csv'
            df.to_csv(csv_path, index=False)
            
            print(f"Updated RenderingPackage.csv with {len(df)} active projects")
            if debug:
                print("Active rendering packages:")
                for _, row in df.iterrows():
                    print(f"  - {row['JobCode']}: {row['ProjectName']} ({row['Status']})")
            
            return True
        else:
            print("No active rendering packages found")
            # Create empty file with headers
            df = pd.DataFrame(columns=['JobCode', 'ProjectName', 'Status'])
            df.to_csv('Payroll\\Input\\RenderingPackage.csv', index=False)
            return True
            
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return False
    except Exception as e:
        print(f"Error updating rendering package: {e}")
        return False





    
def get_ssd_profits_from_hours_journal():
    """
    Read the Hours Journal and extract employee name, code, and SSD profits
    Returns a DataFrame with EmployeeNumber, EmployeeName, and SSD_Profits
    """
    # Find the hours journal file that starts with the specified name
    input_folder = 'Payroll\\Input'
    hours_journal_file = None
    for file in os.listdir(input_folder):
        if file.startswith('Hours Journal - Susan Strauss Hours Journal'):
            hours_journal_file = os.path.join(input_folder, file)
            break

    if not hours_journal_file:
        raise ValueError("Could not find Hours Journal file starting with 'Hours Journal - Susan Strauss Hours Journal' in the Input folder")

    # Read the Hours Journal file
    hoursjournal = pd.read_excel(hours_journal_file)
    hours_journal = pd.DataFrame(hoursjournal)
    hours_journal = hours_journal.dropna(how='all', axis=0)
    hours_journal = hours_journal.dropna(how='all', axis=1)
    
    # Find the header row by looking for 'SSD Profits' column
    header_row_idx = None
    for i in range(len(hours_journal)):
        row_values = hours_journal.iloc[i].astype(str).str.lower()
        if any('ssd profit' in val for val in row_values):
            header_row_idx = i
            break
    
    if header_row_idx is None:
        raise ValueError("Could not find 'SSD Profits' column in Hours Journal")
    
    # Set the header row as column names
    header_row = hours_journal.iloc[header_row_idx]
    hours_journal.columns = header_row.values
    
    # Keep only data rows (after header)
    data_rows = hours_journal.iloc[header_row_idx + 1:].copy()
    
    # Find the SSD Profits column by name
    ssd_profits_col = None
    for col in data_rows.columns:
        if 'ssd profit' in str(col).lower():
            ssd_profits_col = col
            break
    
    if ssd_profits_col is None:
        raise ValueError("Could not find SSD Profits column in the data")
    
    # Find the Activity column 
    activity_col = None
    for col in data_rows.columns:
        if 'activity' in str(col).lower():
            activity_col = col
            break
    
    if activity_col is None:
        raise ValueError("Could not find Activity column in the data")
    
    # Extract employee information using the same logic as original code
    # Employee info appears in rows where most other columns are empty
    data_rows['Employee'] = data_rows[activity_col].where(data_rows.iloc[:, 2:].isnull().all(1))
    data_rows['Employee'] = data_rows['Employee'].fillna(method='ffill')
    
    # Filter to rows that have numeric SSD Profits data
    contains_employee_total = data_rows.astype(str).apply(
        lambda row: row.str.lower().str.contains('employee totals', na=False).any(), axis=1
    )
    
    data_rows = data_rows[
        pd.to_numeric(data_rows[ssd_profits_col], errors='coerce').notnull() & 
        contains_employee_total
    ].copy()
    
    # Extract employee number and name from the filled Employee column
    # Employee format is like "1 / Aliza"
    data_rows[['EmployeeNumber', 'EmployeeName']] = data_rows['Employee'].str.split(' / ', expand=True)
    
    # Clean up the data
    data_rows['EmployeeNumber'] = pd.to_numeric(data_rows['EmployeeNumber'], errors='coerce')
    data_rows['SSD_Profits'] = pd.to_numeric(data_rows[ssd_profits_col], errors='coerce')
    
    # Remove rows where we couldn't extract employee info
    data_rows = data_rows.dropna(subset=['EmployeeNumber', 'EmployeeName', 'SSD_Profits']).copy()
    data_rows['EmployeeNumber'] = data_rows['EmployeeNumber'].astype(int)
    
    # Group by employee to get total SSD Profits per employee
    result = data_rows.groupby(['EmployeeNumber', 'EmployeeName']).agg({
        'SSD_Profits': 'sum'
    }).reset_index()
    
    # Round profits to 2 decimal places
    result['SSD_Profits'] = result['SSD_Profits'].round(2)
    
    return result
if __name__ == "__main__":
    main()