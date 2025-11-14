from flask_mail import Message
from flask import current_app
from . import mail

def send_approval_email(recipient_email, approve_link):
    """Send the approval confirmation email."""
    subject = "Confirm your animal listing on UdomiMe"
    body = f"""Hello!

Thank you for posting your pet on UdomiMe.

Please click the link below to approve your listing:

{approve_link}

If you did not submit this listing, you can safely ignore this email.
"""
    msg = Message(subject=subject, recipients=[recipient_email], body=body)
    with current_app.app_context():
        mail.send(msg)
