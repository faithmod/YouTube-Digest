import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
import os
from dotenv import load_dotenv
import json

load_dotenv("email.env") # loads environment variables (email and password)
sender_email = os.getenv('EMAIL_ADDRESS')
sender_password = os.getenv('EMAIL_PASSWORD')


def init_database():
    # creates a database that logs all sent videos - means you don't get the same videos twice!
    conn = sqlite3.connect('videos.db')
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS videos (
            id TEXT PRIMARY KEY,
            channel_id TEXT,
            title TEXT,
            channel TEXT,
            published TEXT,
            priority INTEGER DEFAULT 0,
            sent_date TEXT
        )
    """)
    conn.commit()
    conn.close()

def load_settings():
    # creates a json file for your settings; loads one if it exists
    default_settings = {
        'sender_name': 'YouTube Digest',
        'recipient_email': '',
        'hours': 24,
        'priority_channels': [],
        'max_results_per_channel': 50
    }
    
    if not os.path.exists('settings.json'): # creates json file with default settings to start of with
        save_settings(default_settings)
        return default_settings
    
    try:
        with open('settings.json', 'r') as file:
            return json.load(file)
    except:
        return default_settings # loads default settings just in case your settings don't open (would be weird)

def save_settings(settings):
    # saves your settings!
    with open('settings.json', 'w') as file:
        json.dump(settings, file, indent=4)

def format_email_html(videos):
    # this is the email html that will be used!
    html = """
    <html>
    <body style="
        font-family: consolas, monospace; 
        max-width: 360px; 
        margin: 0 auto;
        align-items: center;
        justify-content: center;">
        <h1 style="color: #b04d46;">Your YouTube Digest</h1>
        <hr style="margin-bottom: 20px; margin-top: 20px; border: 1px solid #b04d46;">
    """
    if len(videos) > 0:
        for video in videos:
            html+= f"""
            <div style="
            margin: 20px 0; 
            padding: 15px; 
            border: 2px solid #{"c78616" if video['priority'] == 1 else "b04d46"}; 
            border-radius: 4px; 
            display: block;
            {"background: #b04d46;" if video['priority'] == 1 else ""}">
            
                <a href="https://www.youtube.com/watch?v={video['id']}">
                    <img src="{video['v_thumbnail']}" style="max-width: 300px; border-radius: 4px; display: block; margin: 0 auto;">
                </a>
                <h3><a href="https://www.youtube.com/watch?v={video['id']}" style="color: #{"0d0303" if video['priority'] == 1 else "b04d46"}; text-decoration: none;">
                    {video['title']}
                </a></h3>
                <div style="display: flex; align-items: center; gap: 10px; justify-content: center;">
                    <img src="{video['c_thumbnail']}" style="max-width: 30px; border-radius: 4px; margin-right: 10px;">
                    <a href="https://www.youtube.com/channel/{video['channel_id']}" style="text-decoration: none; color: #{"3d1b19" if video['priority'] == 1 else "606060"};">
                        {video['channel']}
                    </a>
                </div>
            </div>
            """
    else:
        html += "<h2><i>No videos to display :(</i></h2>"
    html += """
        <a href="https://github.com/faithmod" style="text-decoration: none; font-style: italic; font-size: 10px; color: #606060">
            Made with love by faithmod <3
        </a>
    """
    html += "</body></html>"
    return html

def validator():
    settings = load_settings() # checks for recipient email!
    if ('@' and '.') not in settings.get('recipient_email', None):
        print("hello")
        raise ValueError("You need to set a recipient address!")
    else:
        recipient_email = settings['recipient_email']
    
    if not sender_email or not sender_password:
        raise ValueError("You need to set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables!")
    return recipient_email

def send_email(subject, recipient_email, html_content):
    # this is what sends your email (only from gmail soz)
    
    message = MIMEText(html_content, 'html')
    message['Subject'] = subject
    message['From'] = formataddr(("YouTube Digest",sender_email))
    message['To'] = recipient_email
    
    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls() # upgrades to TLS
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, message.as_string())