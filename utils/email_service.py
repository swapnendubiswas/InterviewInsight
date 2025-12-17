import smtplib
from email.message import EmailMessage

# ================= CONFIG ================= #
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465

SMTP_USER = "swapnendubiswas441@gmail.com"   # ✅ your gmail
SMTP_PASS = "ibnf cvum rmoo hkgz"    # ✅ Gmail App Password (NOT normal password)
# ==========================================


# ---------- Simple text email (optional) ---------- #
def send_email(to_email, message):
    msg = EmailMessage()
    msg["Subject"] = "InterviewInsight Notification"
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg.set_content(message)

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.send_message(msg)
        print(f"Email sent successfully to {to_email}")
    except Exception as e:
        print("ERROR sending email:", e)


# ---------- SEND EMAIL WITH PDF ATTACHMENT ---------- #
def send_email_with_pdf(to_email, pdf_buffer):
    msg = EmailMessage()
    msg["Subject"] = "Interview Performance Report"
    msg["From"] = SMTP_USER
    msg["To"] = to_email

    msg.set_content(
        "Hello,\n\n"
        "Please find attached your Interview Performance Report.\n\n"
        "Best regards,\n"
        "InterviewInsight Team"
    )

    # Attach PDF
    msg.add_attachment(
        pdf_buffer.getvalue(),
        maintype="application",
        subtype="pdf",
        filename="Interview_Report.pdf"
    )

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.send_message(msg)

        print(f"PDF Report successfully sent to {to_email}!")

    except Exception as e:
        print("ERROR sending PDF email:", e)
