# main.py
import sys
import time
import config
from patient_ui import PatientUI
from telegram_bot import TelegramBot

# --- Mock Objects for Testing ---
# These classes simulate your real database and eye tracker.
# This allows you to run the UI without needing the actual hardware.

class MockDatabase:
    """A fake database class for demonstration purposes."""
    def log_request(self, patient_id, request_type, metadata):
        print(f"[Database] Logging request for {patient_id}: {request_type} with metadata {metadata}")
        # In a real database, you would insert a record here.
        return f"request_{int(time.time())}"

# --- Main Execution ---
def main():
    """
    Initializes and runs the Patient Assistance System.
    """
    print("Starting Patient Assistance System...")

    # Initialize mock objects
    mock_db = MockDatabase()
    
    # Initialize the Telegram Bot
    try:
        # Make sure to fill in your credentials in config.py
        bot = TelegramBot(token=config.BOT_TOKEN, chat_id=config.CAREGIVER_CHAT_ID)
        print("Telegram Bot initialized successfully.")
    except (ValueError, AttributeError) as e:
        print(f"---! CONFIGURATION ERROR !---")
        print(f"Could not initialize Telegram Bot: {e}")
        print("Please update your details in the 'config.py' file.")
        # You can decide if you want the program to exit or continue without the bot
        bot = None # Continue without a bot
        # sys.exit(1) # Or uncomment to exit

    # Initialize the UI with camera eye tracking enabled.
    ui = PatientUI(
        db=mock_db, 
        telegram_bot=bot, 
        eye_tracker=None, 
        camera_enabled=False,
        camera_eye_tracker_enabled=True # This enables the eye tracking feature
    )
    
    print("Launching Patient UI. Press ESC or close the window to exit.")
    ui.run()

    print("Application has been shut down gracefully.")

if __name__ == "__main__":
    main()
