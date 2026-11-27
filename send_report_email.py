import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText

SMTP_SERVER = "smtp.mailtrap.io" # Textbook says this, let's try. (Note: Mailtrap docs now say sandbox.smtp...)
SMTP_PORT = 587
SMTP_USER = "f0ccf5fc49e212"
SMTP_PASSWORD = "23b53f18c0fddb"
FROM_EMAIL = "your_email@mailtrap.io"
TO_EMAIL = "recipient_email@mailtrap.io"
PDF_ATTACHMENT = "tasks_report.pdf"

msg = MIMEMultipart()
msg['From'] = FROM_EMAIL
msg['To'] = TO_EMAIL
msg['Subject'] = "Отчет по задачам"

body = "Прилагается отчет."
msg.attach(MIMEText(body, 'plain', 'utf-8'))

# Handle file attachment carefully
try:
    with open(PDF_ATTACHMENT, "rb") as f:
        pdf = MIMEApplication(f.read(), Name=PDF_ATTACHMENT)
    pdf['Content-Disposition'] = f'attachment; filename="{PDF_ATTACHMENT}"'
    msg.attach(pdf)
except FileNotFoundError:
    print(f"Файл {PDF_ATTACHMENT} не найден. Отправляем без вложения.")

try:
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
    print("Отчёт успешно отправлен по email.")
except Exception as e:
    print(f"Ошибка отправки: {e}")