import smtplib
import requests
import subprocess
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

class AlertSystem:
    def __init__(self, config=None):
        self.config = config or {}
        self.last_alerts = {}  # Prevent spam
    
    def should_send_alert(self, url, alert_type):
        """Check if we should send alert (rate limiting)"""
        key = f"{url}_{alert_type}"
        now = datetime.now()
        
        if key in self.last_alerts:
            last_alert = self.last_alerts[key]
            # Don't send same alert within 10 minutes
            if (now - last_alert).seconds < 600:
                return False
        
        self.last_alerts[key] = now
        return True
    
    def send_email_alert(self, subject, message):
        """Send email alert (requires configuration)"""
        email_config = self.config.get('email', {})
        
        if not all(k in email_config for k in ['smtp_server', 'smtp_port', 'username', 'password', 'to_email']):
            print("⚠️ Email configuration incomplete - skipping email alert")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = email_config['username']
            msg['To'] = email_config['to_email']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            
            text = msg.as_string()
            server.sendmail(email_config['username'], email_config['to_email'], text)
            server.quit()
            
            print(f"📧 Email alert sent: {subject}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
    
    def send_telegram_alert(self, message):
        """Send Telegram alert (requires bot token and chat ID)"""
        telegram_config = self.config.get('telegram', {})
        
        if not all(k in telegram_config for k in ['bot_token', 'chat_id']):
            print("⚠️ Telegram configuration incomplete - skipping Telegram alert")
            return False
        
        try:
            url = f"https://api.telegram.org/bot{telegram_config['bot_token']}/sendMessage"
            data = {
                'chat_id': telegram_config['chat_id'],
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                print(f"📱 Telegram alert sent")
                return True
            else:
                print(f"❌ Failed to send Telegram message: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to send Telegram alert: {e}")
            return False
    
    def send_desktop_notification(self, title, message):
        """Send desktop notification (Linux/macOS)"""
        try:
            if os.name == 'posix':  # Linux/macOS
                subprocess.run(['notify-send', title, message], check=True)
                print(f"🖥️ Desktop notification sent: {title}")
                return True
            else:
                print("⚠️ Desktop notifications not supported on this OS")
                return False
                
        except Exception as e:
            print(f"❌ Failed to send desktop notification: {e}")
            return False
    
    def alert_site_down(self, url, latency=None):
        """Send alerts when a site goes down"""
        if not self.should_send_alert(url, 'down'):
            return
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        subject = f"🚨 SITE DOWN: {url}"
        message = f"Alert: {url} is down!\nTime: {timestamp}"
        
        if latency:
            message += f"\nLast response time: {latency}ms"
        
        # Send all configured alerts
        self.send_email_alert(subject, message)
        self.send_telegram_alert(f"🚨 <b>SITE DOWN</b>\\n{url}\\nTime: {timestamp}")
        self.send_desktop_notification(subject, f"{url} is down!")
    
    def alert_site_unstable(self, url):
        """Send alerts when a site becomes unstable"""
        if not self.should_send_alert(url, 'unstable'):
            return
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        subject = f"⚠️ SITE UNSTABLE: {url}"
        message = f"Warning: {url} is showing instability (3+ failures in recent checks)\\nTime: {timestamp}"
        
        # Send all configured alerts
        self.send_email_alert(subject, message)
        self.send_telegram_alert(f"⚠️ <b>SITE UNSTABLE</b>\\n{url}\\nTime: {timestamp}")
        self.send_desktop_notification(subject, f"{url} is unstable!")
    
    def alert_site_recovered(self, url):
        """Send alerts when a site recovers"""
        if not self.should_send_alert(url, 'recovered'):
            return
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        subject = f"✅ SITE RECOVERED: {url}"
        message = f"Good news: {url} is back online!\\nTime: {timestamp}"
        
        # Send all configured alerts
        self.send_email_alert(subject, message)
        self.send_telegram_alert(f"✅ <b>SITE RECOVERED</b>\\n{url}\\nTime: {timestamp}")
        self.send_desktop_notification(subject, f"{url} is back online!")
