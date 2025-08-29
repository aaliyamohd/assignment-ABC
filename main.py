from flask import Flask, request, render_template, redirect, url_for
import time
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from threading import Thread

app = Flask(__name__)

# In-memory storage for feedback data
feedback_data = []

def send_email_notification(rating, comments):
    """Send email notification with a 2-hour delay"""
    def delayed_send():
        # Simulate 2-hour delay (7200 seconds)
        # For testing purposes, you can change this to a smaller value like 10 seconds
        time.sleep(10)  # Change to 7200 for actual 2-hour delay
        
        try:
            # Email configuration
            smtp_server = "smtp.gmail.com"
            smtp_port = 587
            sender_email = os.environ.get('SENDER_EMAIL', 'your-email@gmail.com')
            sender_password = os.environ.get('EMAIL_PASSWORD', '')
            recipient_email = os.environ.get('RECIPIENT_EMAIL', 'your-email@example.com')
            
            if not sender_password:
                print("Email password not set in environment variables")
                return
            
            # Create message
            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = recipient_email
            message["Subject"] = "New Customer Feedback Received"
            
            # Email body
            body = f"""
            New feedback has been submitted:
            
            Rating: {rating}/5
            Comments: {comments}
            
            This email was sent automatically after a 2-hour delay.
            """
            
            message.attach(MIMEText(body, "plain"))
            
            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(message)
            
            print(f"Email notification sent for feedback with rating {rating}")
            
        except Exception as e:
            print(f"Failed to send email: {e}")
    
    # Start email sending in a separate thread to avoid blocking the response
    email_thread = Thread(target=delayed_send)
    email_thread.daemon = True
    email_thread.start()

@app.route('/')
def feedback_form():
    return render_template('feedback_form.html')

@app.route('/submit-feedback', methods=['POST'])
def submit_feedback():
    rating = request.form.get('rating')
    comments = request.form.get('comments')
    
    # Store feedback in memory
    feedback_entry = {
        'rating': rating,
        'comments': comments,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    feedback_data.append(feedback_entry)
    
    # Send email notification with delay
    send_email_notification(rating, comments)
    
    return redirect(url_for('thank_you'))

@app.route('/thank-you')
def thank_you():
    return render_template('thank_you.html')

@app.route('/admin')
def admin():
    """Admin page to view all feedback (bonus feature)"""
    return render_template('admin.html', feedback_data=feedback_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)