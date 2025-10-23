import cv2
import numpy as np
import time
import math


class VirtualKeyboardWithHandTracking:
    def __init__(self):
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise Exception("Could not open camera")

        # Set camera resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
            max_num_hands=1
        )
        self.mp_drawing = mp.solutions.drawing_utils

        # Keyboard layout
        self.keyboard_layout = [
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '='],
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', "'", '\\'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'SHIFT'],
            ['SPACE', 'CLEAR', 'ENTER']
        ]

        # Keyboard dimensions
        self.key_width = 50
        self.key_height = 50
        self.key_margin = 5
        self.keyboard_height = len(self.keyboard_layout) * (self.key_height + self.key_margin) + 20
        self.keyboard_y_start = 20

        # Message board
        self.message = ""
        self.message_board_height = 100
        self.message_board_y_start = self.keyboard_height + 30

        # Special keys
        self.shift_pressed = False
        self.last_key_pressed = None
        self.key_press_duration = 0.5  # seconds
        self.key_press_time = 0
        self.hover_duration = 0.5  # seconds to hover before a key is "clicked"
        self.hover_start_time = 0
        self.current_hover_key = None

        # Colors
        self.key_color = (200, 200, 200)
        self.key_hover_color = (150, 200, 150)
        self.key_pressed_color = (100, 200, 100)
        self.text_color = (0, 0, 0)
        self.board_color = (240, 240, 240)
        self.finger_tip_color = (0, 0, 255)
        self.finger_base_color = (255, 0, 0)

        # Click detection
        self.click_threshold = 30  # Distance between thumb tip and index finger tip to detect a click
        self.last_click_time = 0
        self.click_cooldown = 0.5  # seconds between clicks

    def draw_keyboard(self, frame):
        # Create a semi-transparent overlay for the keyboard
        overlay = frame.copy()
        keyboard_rect = (0, self.keyboard_y_start, frame.shape[1], self.keyboard_height)
        cv2.rectangle(overlay, (keyboard_rect[0], keyboard_rect[1]),
                      (keyboard_rect[0] + keyboard_rect[2], keyboard_rect[1] + keyboard_rect[3]),
                      (50, 50, 50), -1)

        # Blend the overlay with the frame
        alpha = 0.7
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        # Draw keys
        for row_idx, row in enumerate(self.keyboard_layout):
            # Calculate row width to center it
            row_width = len(row) * (self.key_width + self.key_margin)
            start_x = (frame.shape[1] - row_width) // 2

            for col_idx, key in enumerate(row):
                x = start_x + col_idx * (self.key_width + self.key_margin)
                y = self.keyboard_y_start + row_idx * (self.key_height + self.key_margin)

                # Adjust width for special keys
                if key == 'SPACE':
                    key_width = 300
                elif key == 'CLEAR':
                    key_width = 100
                elif key == 'ENTER':
                    key_width = 100
                elif key == 'SHIFT':
                    key_width = 100
                else:
                    key_width = self.key_width

                # Check if this key is currently pressed or hovered
                is_pressed = (self.last_key_pressed == key and
                              time.time() - self.key_press_time < self.key_press_duration)
                is_hovered = (self.current_hover_key == key)

                # Draw key
                if is_pressed:
                    color = self.key_pressed_color
                elif is_hovered:
                    color = self.key_hover_color
                else:
                    color = self.key_color

                cv2.rectangle(frame, (x, y), (x + key_width, y + self.key_height), color, -1)
                cv2.rectangle(frame, (x, y), (x + key_width, y + self.key_height), (0, 0, 0), 1)

                # Draw key label
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.6
                thickness = 2

                # Adjust text position based on key size
                text_size = cv2.getTextSize(key, font, font_scale, thickness)[0]
                text_x = x + (key_width - text_size[0]) // 2
                text_y = y + (self.key_height + text_size[1]) // 2

                cv2.putText(frame, key, (text_x, text_y), font, font_scale, self.text_color, thickness)

        return frame

    def draw_message_board(self, frame):
        # Draw message board background
        board_rect = (10, self.message_board_y_start, frame.shape[1] - 20, self.message_board_height)
        cv2.rectangle(frame, (board_rect[0], board_rect[1]),
                      (board_rect[0] + board_rect[2], board_rect[1] + board_rect[3]),
                      self.board_color, -1)
        cv2.rectangle(frame, (board_rect[0], board_rect[1]),
                      (board_rect[0] + board_rect[2], board_rect[1] + board_rect[3]),
                      (0, 0, 0), 1)

        # Draw message text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2
        text_x = board_rect[0] + 10
        text_y = board_rect[1] + 40

        # Word wrap if message is too long
        max_chars_per_line = (board_rect[2] - 20) // 15  # Approximate characters per line
        lines = []
        current_line = ""

        for char in self.message:
            if len(current_line) >= max_chars_per_line:
                lines.append(current_line)
                current_line = char
            else:
                current_line += char

        if current_line:
            lines.append(current_line)

        # Draw each line
        for i, line in enumerate(lines):
            if i >= 2:  # Maximum 2 lines
                break
            line_y = text_y + i * 30
            cv2.putText(frame, line, (text_x, line_y), font, font_scale, self.text_color, thickness)

        return frame

    def get_key_at_position(self, x, y):
        # Check if position is within keyboard area
        if y < self.keyboard_y_start or y > self.keyboard_y_start + self.keyboard_height:
            return None

        for row_idx, row in enumerate(self.keyboard_layout):
            row_y_start = self.keyboard_y_start + row_idx * (self.key_height + self.key_margin)
            row_y_end = row_y_start + self.key_height

            if y >= row_y_start and y <= row_y_end:
                # Calculate row width to center it
                row_width = len(row) * (self.key_width + self.key_margin)
                start_x = (self.cap.get(cv2.CAP_PROP_FRAME_WIDTH) - row_width) // 2

                for col_idx, key in enumerate(row):
                    key_x_start = start_x + col_idx * (self.key_width + self.key_margin)

                    # Adjust width for special keys
                    if key == 'SPACE':
                        key_width = 300
                    elif key == 'CLEAR':
                        key_width = 100
                    elif key == 'ENTER':
                        key_width = 100
                    elif key == 'SHIFT':
                        key_width = 100
                    else:
                        key_width = self.key_width

                    key_x_end = key_x_start + key_width

                    if x >= key_x_start and x <= key_x_end:
                        return key

        return None

    def handle_key_press(self, key):
        if key is None:
            return

        self.last_key_pressed = key
        self.key_press_time = time.time()

        if key == 'SHIFT':
            self.shift_pressed = not self.shift_pressed
        elif key == 'CLEAR':
            self.message = ""
        elif key == 'ENTER':
            self.message += "\n"
        elif key == 'SPACE':
            self.message += " "
        else:
            # Add the character to the message
            if self.shift_pressed:
                self.message += key.upper()
            else:
                self.message += key.lower()

            # Reset shift after typing a character
            if self.shift_pressed:
                self.shift_pressed = False

    def detect_click(self, hand_landmarks):
        # Get the positions of thumb tip and index finger tip
        thumb_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        index_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]

        # Calculate the distance between thumb tip and index finger tip
        distance = math.sqrt((thumb_tip.x - index_tip.x) ** 2 + (thumb_tip.y - index_tip.y) ** 2)

        # Check if the distance is below the threshold (fingers are touching)
        if distance < self.click_threshold / 1000:  # Normalize by 1000 because landmarks are normalized
            current_time = time.time()
            if current_time - self.last_click_time > self.click_cooldown:
                self.last_click_time = current_time
                return True
        return False

    def run(self):
        cv2.namedWindow('Virtual Keyboard with Hand Tracking', cv2.WINDOW_NORMAL)

        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            # Flip the frame horizontally (mirror effect)
            frame = cv2.flip(frame, 1)

            # Convert the BGR image to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Process the frame and find hands
            results = self.hands.process(rgb_frame)

            # Draw keyboard and message board
            frame = self.draw_keyboard(frame)
            frame = self.draw_message_board(frame)

            # Draw hand landmarks and detect clicks
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw the hand annotations on the image
                    self.mp_drawing.draw_landmarks(
                        frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

                    # Get the index finger tip position
                    index_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    h, w, _ = frame.shape
                    x, y = int(index_tip.x * w), int(index_tip.y * h)

                    # Draw a circle at the index finger tip
                    cv2.circle(frame, (x, y), 10, self.finger_tip_color, -1)

                    # Check which key is under the finger
                    key = self.get_key_at_position(x, y)

                    # Handle hover effect
                    if key:
                        if key != self.current_hover_key:
                            self.current_hover_key = key
                            self.hover_start_time = time.time()

                        # Check if we've been hovering long enough
                        if time.time() - self.hover_start_time > self.hover_duration:
                            # Check for click gesture
                            if self.detect_click(hand_landmarks):
                                self.handle_key_press(key)
                                self.current_hover_key = None
                    else:
                        self.current_hover_key = None

            # Display the frame
            cv2.imshow('Virtual Keyboard with Hand Tracking', frame)

            # Check for ESC key to exit
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                break

        # Release resources
        self.cap.release()
        cv2.destroyAllWindows()


# Import MediaPipe at the top level
import mediapipe as mp

if __name__ == "__main__":
    try:
        keyboard = VirtualKeyboardWithHandTracking()
        keyboard.run()
    except Exception as e:
        print(f"Error: {e}")