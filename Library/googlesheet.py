import gspread
import pygsheets
import pandas as pd
from datetime import datetime, timedelta
import ssl
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from email.mime.text import MIMEText

"""
This script is used to print data to google sheets
service_account_file_name: the name of the downloaded keys from the service account file
sheet_name: the name of the google sheet
worksheet_name: the name of the worksheet
data: the data to be printed to the google sheet
"""
class google_sheet:
    def print_to_googleSheet(self, service_account_file_name, sheet_name, worksheet_name, data):
        client = pygsheets.authorize(service_account_file=service_account_file_name)
        spreadsht = client.open(sheet_name)
        worksheet = spreadsht.worksheet("title", worksheet_name)
        worksheet.set_dataframe(data, start='A1', copy_index=False, copy_head=True, fit=True, escape_formulae=False)
        print("done")

    def read_from_googleSheet(self, service_account_file_name, sheet_name, worksheet_name):
        client = pygsheets.authorize(service_account_file=service_account_file_name)
        spreadsht = client.open(sheet_name)
        worksheet = spreadsht.worksheet("title", worksheet_name)
        data = worksheet.get_as_df()
        return data