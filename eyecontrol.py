import cv2
import mediapipe as mp
import pyautogui
import math
import time

# --- Constants for customization ---
# Blinking sensitivity
EYE_AR_THRESH = 0.20  # Lower value means more sensitivity to blinks
EYE_AR_CONSEC_FRAMES = 2 # Number of consecutive frames the eye must be closed to register a blink

# --- Initialization ---
# Counters and flags
BLINK_COUNTER = 0
LAST_CLICK_TIME = 0
CLICK_DELAY = 0.5 # Seconds to wait between clicks

# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True, # This enables iris landmark detection
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Initialize PyAutoGUI and get screen dimensions
pyautogui.FAILSAFE = False
screen_width, screen_height = pyautogui.size()

# Start webcam capture
cap = cv2.VideoCapture(0)

# Function to calculate Eye Aspect Ratio (EAR)
def eye_aspect_ratio(eye_landmarks, image_shape):
    h, w = image_shape
    # Get vertical and horizontal points for the eye
    # These indices are specific to MediaPipe's 478 landmarks for the left eye
    p1 = eye_landmarks[160] # Top-corner
    p2 = eye_landmarks[144] # Bottom-corner
    p3 = eye_landmarks[33]  # Left-corner
    p4 = eye_landmarks[133] # Right-corner
    
    # Calculate pixel coordinates
    p1_px = (int(p1.x * w), int(p1.y * h))
    p2_px = (int(p2.x * w), int(p2.y * h))
    p3_px = (int(p3.x * w), int(p3.y * h))
    p4_px = (int(p4.x * w), int(p4.y * h))
    
    vertical_dist = math.hypot(p1_px[0] - p2_px[0], p1_px[1] - p2_px[1])
    horizontal_dist = math.hypot(p3_px[0] - p4_px[0], p3_px[1] - p4_px[1])
    
    if horizontal_dist == 0:
        return 0
    
    ear = vertical_dist / horizontal_dist
    return ear

print("Starting eye tracking. Look around to move the cursor.")
print("Blink your left eye to click. Press 'q' to quit.")

while cap.isOpened():
    success, image = cap.read()
    if not success:
        break

    # Flip image for a mirror view and convert to RGB
    image = cv2.flip(image, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Process image to find face landmarks
    results = face_mesh.process(image_rgb)

    if results.multi_face_landmarks:
        # We only use the first detected face
        face_landmarks = results.multi_face_landmarks[0].landmark
        
        # --- MOUSE MOVEMENT using left iris ---
        # Landmark 473 is a central point in the left iris
        left_iris = face_landmarks[473]
        
        # Map normalized iris coordinates to screen coordinates
        # We flip the x-coordinate so it feels natural
        screen_x = screen_width * (1 - left_iris.x)
        screen_y = screen_height * left_iris.y
        
        # Move the mouse
        pyautogui.moveTo(screen_x, screen_y, duration=0)
        
        # --- CLICK DETECTION using left eye blink ---
        left_ear = eye_aspect_ratio(face_landmarks, image.shape[:2])
        
        # Check if EAR is below the blink threshold
        if left_ear < EYE_AR_THRESH:
            BLINK_COUNTER += 1
        else:
            # If the eye was closed for a sufficient number of frames, it's a blink
            if BLINK_COUNTER >= EYE_AR_CONSEC_FRAMES:
                # Check delay to prevent multiple clicks
                if (time.time() - LAST_CLICK_TIME) > CLICK_DELAY:
                    pyautogui.click()
                    print("Click!")
                    LAST_CLICK_TIME = time.time()
            # Reset the blink counter
            BLINK_COUNTER = 0

        # Visualization: Draw a circle on the iris
        h, w, _ = image.shape
        cx, cy = int(left_iris.x * w), int(left_iris.y * h)
        cv2.circle(image, (cx, cy), 5, (0, 255, 0), cv2.FILLED)

    # Display the output
    cv2.imshow('Eye Controlled Mouse - Press Q to Quit', image)

    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
print("Program stopped.")