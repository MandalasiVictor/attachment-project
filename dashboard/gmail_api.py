# Importing necessary libraries
import imaplib
import email
from email.header import decode_header
import time
import yaml  # type: ignore # To load saved login credentials from a yaml file

# Load credentials from a YAML file
with open("credentials.yml") as f:
    content = f.read()
    
my_credentials = yaml.load(content, Loader=yaml.FullLoader)

# Extract the user name and password from the YAML file
user, password = my_credentials["user"], my_credentials["password"]

# URL for IMAP connection
imap_url = 'imap.gmail.com'

# Establishing the connection with GMAIL using SSL
my_mail = imaplib.IMAP4_SSL(imap_url)

# Log in using credentials
my_mail.login(user, password)

# Select the Inbox to fetch messages
my_mail.select('Inbox')

def clean_subject(subject):
    subject, encoding = decode_header(subject)[0]
    if isinstance(subject, bytes):
        # Decode the subject if it is in bytes
        subject = subject.decode(encoding if encoding else 'utf-8')
    return subject

def get_emails():
    # Search for unread emails
    status, msg_nums = my_mail.search(None, 'UNSEEN')
    if status != 'OK':
        print("No new emails found.")
        return
    
    for num in msg_nums[0].split():
        typ, msg_data = my_mail.fetch(num, '(RFC822)')
        if typ != 'OK':
            print(f"Failed to fetch {num}.")
            continue

        # Parse the email's bytes for the message object
        msg = email.message_from_bytes(msg_data[0][1])
        
        # Decode the email subject
        subject = clean_subject(msg['subject'] if msg['subject'] else "No Subject")
        
        # Get the sender
        from_ = msg['from']
        
        # Handle the content
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                cdispo = str(part.get('Content-Disposition'))
                if ctype == 'text/plain' and 'attachment' not in cdispo:
                    body = part.get_payload(decode=True)  # decode
                    break
        else:
            body = msg.get_payload(decode=True)

        print(f"From: {from_}")
        print(f"Subject: {subject}")
        print(f"Body: {body.decode('utf-8') if body else 'No Content'}\n")

def listen_for_emails(interval=60):
    try:
        while True:
            print("Checking for new emails.")
            get_emails()
            print(f"Sleeping for {interval} seconds.\n")
            time.sleep(interval)  # sleep for a given interval then check again
    except KeyboardInterrupt:
        print("Stopped listening for emails.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Start listening for new emails
listen_for_emails()
