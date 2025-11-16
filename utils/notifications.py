import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- DUMMY FUNCTION (as requested) ---

def send_email_notification(owner_email, plate_number, expiry_status, owner_name):
    """
    DUMMY function to simulate sending an email notification.
    Prints the email content to the console.
    
    A real implementation (commented out below) would use smtplib.
    """
    
    subject = f"URGENT: Vehicle Registration Expiry Alert ({plate_number})"
    body = f"""
    Dear {owner_name},
    
    This is an automated notification regarding your vehicle with number plate: {plate_number}.
    
    Our system has detected that your vehicle's registration status is:
    
    ** {expiry_status} **
    
    Please contact your local RTO immediately to resolve this issue, avoid fines,
    and discuss the process for renewal or extension.
    
    Regards,
    AI-Based RTO Monitoring System
    """
    
    print("--- DUMMY EMAIL NOTIFICATION ---")
    print(f"To: {owner_email}")
    print(f"Subject: {subject}")
    print(body)
    print("---------------------------------")
    
    return True

# --- REAL SMTP IMPLEMENTATION (Example) ---
#
# def send_email_notification_real(owner_email, plate_number, expiry_status, owner_name):
#     """
#     REAL function to send an email using SMTP.
#     Requires configuration of an email service (e.g., Gmail, SendGrid).
#     """
#     # --- CONFIGURATION (Use environment variables in production) ---
#     SMTP_SERVER = "smtp.gmail.com"
#     SMTP_PORT = 587  # For TLS
#     SENDER_EMAIL = "your-email@gmail.com"
#     SENDER_PASSWORD = "your-app-password"  # Use Google App Passwords
#     # -----------------------------------------------------------
    
#     # Create the email
#     message = MIMEMultipart("alternative")
#     message["Subject"] = f"URGENT: Vehicle Registration Expiry Alert ({plate_number})"
#     message["From"] = SENDER_EMAIL
#     message["To"] = owner_email
    
#     body = f"""
#     <html>
#     <body>
#         <p>Dear {owner_name},</p>
#         <p>This is an automated notification regarding your vehicle with number plate: <b>{plate_number}</b>.</p>
#         <p>Our system has detected that your vehicle's registration status is:</p>
#         <h3 style="color:red;">{expiry_status}</h3>
#         <p>Please contact your local RTO immediately to resolve this issue, avoid fines,
#         and discuss the process for renewal or extension.</p>
#         <p>Regards,<br>AI-Based RTO Monitoring System</p>
#     </body>
#     </html>
#     """
    
#     message.attach(MIMEText(body, "html"))
    
#     try:
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
#             server.starttls()  # Secure the connection
#             server.login(SENDER_EMAIL, SENDER_PASSWORD)
#             server.sendmail(SENDER_EMAIL, owner_email, message.as_string())
#         print(f"Successfully sent email to {owner_email}")
#         return True
#     except Exception as e:
#         print(f"Failed to send email: {e}")
#         return False