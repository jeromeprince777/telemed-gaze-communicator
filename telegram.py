# main.py
import requests
import time

# --- CONFIGURATION ---
# Replace these with the values you got from the guide
BOT_TOKEN = "8474384043:AAFTeGckG-BhKlOz_ZiiitFkWFF1xHjwT04"
CAREGIVER_CHAT_ID = "7668162420"

def send_telegram_alert(message):
    """
    Sends a message to the specified caregiver via the Telegram Bot API.
    
    Args:
        message (str): The text message to send.
        
    Returns:
        bool: True if the message was sent successfully, False otherwise.
    """
    # This is the URL for the Telegram Bot API's sendMessage method
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    # This dictionary contains the parameters for the API request
    payload = {
        'chat_id': CAREGIVER_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown' # Optional: for formatting like bold, italics
    }
    
    print(f"Attempting to send message: '{message}'")
    
    try:
        # Make the POST request to the Telegram API
        response = requests.post(api_url, data=payload)
        
        # Raise an exception if the request was not successful (e.g., 404, 500)
        response.raise_for_status()
        
        # Check the JSON response from Telegram to ensure 'ok' is true
        if response.json().get("ok"):
            print("Message sent successfully!")
            return True
        else:
            print(f"Telegram API returned an error: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        # Handle network errors, invalid tokens, etc.
        print(f"An error occurred while sending the request: {e}")
        return False

# --- MAIN EXECUTION BLOCK ---
if __name__ == "__main__":
    print("Bot script started. Monitoring for alert conditions...")

    # This is an infinite loop to keep the script running.
    # In a real application, you might run this as a service or a scheduled task.
    while True:
        # ===================================================================
        # ================== YOUR DETECTION LOGIC GOES HERE =================
        # ===================================================================
        #
        # This is the most important part. You need to replace this
        # placeholder logic with your actual detection mechanism.
        #
        # Examples:
        # - Reading data from a sensor (fall detector, heart rate monitor)
        # - Checking if a server is down
        # - Monitoring a log file for a specific error
        # - Receiving an input from another program or a web button
        
        # For this example, we'll just simulate a detection event.
        # Let's pretend this variable becomes True when something is detected.
        is_event_detected = False # Set this to True to test the alert

        # --- Example Simulation ---
        # To make this example runnable, let's just trigger an alert once.
        # In your real code, you would remove this simulation.
        if not hasattr(send_telegram_alert, 'has_been_tested'):
             is_event_detected = True
             send_telegram_alert.has_been_tested = True # Ensure it only runs once
        
        # ===================================================================
        # ================== END OF DETECTION LOGIC =========================
        # ===================================================================
        
        if is_event_detected:
            print("ALERT CONDITION DETECTED!")
            # You can customize this message with details from your detection
            alert_message = (
                "🚨 *URGENT CARE ALERT* 🚨\n\n"
                "An event has been detected that requires your immediate attention.\n\n"
                "Please check on the situation as soon as possible."
            )
            # Call the function to send the alert
            send_telegram_alert(alert_message)
            # Optional: Wait for a while after an alert to avoid spamming
            time.sleep(60)
        else:
            # If no event is detected, just wait and check again.
            print("No event detected. Checking again in 10 seconds...")
            time.sleep(10)

