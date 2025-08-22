# telegram_bot.py
import requests

class TelegramBot:
    """
    A class to handle sending alerts via the Telegram Bot API.
    """
    def __init__(self, token, chat_id):
        """
        Initializes the TelegramBot.

        Args:
            token (str): Your Telegram Bot API token.
            chat_id (str): The chat ID to send messages to.
        """
        if not token or token == "YOUR_BOT_TOKEN_HERE":
            raise ValueError("Telegram Bot Token is not configured.")
        if not chat_id or chat_id == "YOUR_CAREGIVER_CHAT_ID_HERE":
            raise ValueError("Telegram Caregiver Chat ID is not configured.")
            
        self.token = token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{self.token}"

    def send_alert(self, message, patient_id="Unknown"):
        """
        Sends a formatted alert message to the caregiver.

        Args:
            message (str): The core alert message (e.g., "Patient needs water").
            patient_id (str): The ID of the patient, for context.

        Returns:
            bool: True if the message was sent successfully, False otherwise.
        """
        # Format the message with Markdown for better readability
        formatted_message = (
            f"🚨 *Urgent Alert for Patient: {patient_id}* 🚨\n\n"
            f"{message}\n\n"
            f"Please attend to this request immediately."
        )
        
        # The endpoint for sending messages
        send_url = f"{self.api_url}/sendMessage"
        
        payload = {
            'chat_id': self.chat_id,
            'text': formatted_message,
            'parse_mode': 'Markdown'
        }
        
        print(f"Sending Telegram alert: '{message}'")
        
        try:
            response = requests.post(send_url, data=payload, timeout=10)
            # Raise an exception for bad status codes (4xx or 5xx)
            response.raise_for_status()
            
            response_json = response.json()
            if response_json.get("ok"):
                print("Telegram alert sent successfully!")
                return True
            else:
                print(f"Telegram API returned an error: {response_json.get('description')}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"Failed to send Telegram alert due to a network error: {e}")
            return False
        except Exception as e:
            print(f"An unexpected error occurred while sending alert: {e}")
            return False

