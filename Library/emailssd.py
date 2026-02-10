import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from email.mime.text import MIMEText
import requests
import pandas as pd
from datetime import datetime, timedelta
import os 

class send_email_function:
    def compose_email(self, local_path, file_name, email_address, email_subject, body_text):
        message = MIMEMultipart()
        message["From"] = "verifytimesheet@gmail.com"
        message["To"] = email_address
        message["Subject"] = email_subject

        # Read CSV and convert to HTML table
        csv_path = os.path.join(local_path, file_name)
        if file_name.lower().endswith('.csv') and os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                html_table = df.to_html(index=False)
                body_text = f"<p>{body_text}</p><br>{html_table}"
            except Exception as e:
                body_text = f"<p>{body_text}</p><br><b>CSV Data could not be displayed: {str(e)}</b>"

        message.attach(MIMEText(body_text, "html"))

        # Attach file
        with open(csv_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename={file_name}")
            message.attach(part)

        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        smtp_username = "verifytimesheet@gmail.com"
        smtp_password = "cuxh yyew qwsr abgd"
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(message)

    def send_email(self, local_path, file_name, email_address, email_subject, body_text): 
        try:
            self.compose_email(local_path, file_name, email_address, email_subject, body_text)
            print(f"Email sent successfully to {email_address} for file {file_name}")
        except Exception as e:
            print(f"Error sending email for file {file_name}: {str(e)}")
            print(f"Email not sent to {email_address}")