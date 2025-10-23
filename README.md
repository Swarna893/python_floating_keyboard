# Virtual Keyboard with Hand Tracking

A Python application that allows you to type messages using hand gestures in front of your camera. The application overlays a virtual keyboard on your camera feed and detects hand gestures to "click" keys.

## Features

- **Hand Tracking**: Uses MediaPipe to detect and track hand movements
- **Virtual Keyboard**: Full QWERTY keyboard with special keys (SHIFT, SPACE, CLEAR, ENTER)
- **Gesture Control**: Click keys by pinching your thumb and index finger
- **Visual Feedback**: Keys highlight when hovered and change color when clicked
- **Message Board**: Displays the typed message with word wrapping
- **Mirror Effect**: Camera feed is mirrored for a more natural experience

## Requirements

- Python 3.7+
- OpenCV
- NumPy
- MediaPipe

## Installation

1. Clone or download this repository
2. Install the required packages:

```bash
pip install opencv-python numpy mediapipe
```

## Usage

1. Run the script:

```bash
python virtual_keyboard.py
```

2. Show your hand to the camera
3. Move your index finger to hover over keys
4. Pinch your thumb and index finger together to "click" a key
5. Use SHIFT for uppercase letters
6. Use CLEAR to erase the message
7. Use ENTER to add a new line
8. Press ESC to exit the application

## How It Works

1. The application accesses your camera and displays the live feed
2. MediaPipe detects your hand and tracks its landmarks
3. Your index finger acts as a cursor - when you hover over a key, it highlights
4. To "click" a key, bring your thumb and index finger together (pinch gesture)
5. The message appears in the message board below the keyboard

## Customization

You can adjust the following parameters in the code:

- `hover_duration`: Time in seconds to hover before a key can be clicked (default: 0.5)
- `click_threshold`: Distance between thumb tip and index finger tip to detect a click (default: 30)
- `click_cooldown`: Minimum time in seconds between clicks (default: 0.5)
- `key_width`, `key_height`: Size of keyboard keys
- `keyboard_height`: Height of the keyboard area
- `message_board_height`: Height of the message board area

## Troubleshooting

- If the camera doesn't open, make sure it's not being used by another application
- If hand tracking is not working well, ensure you have good lighting and your hand is clearly visible to the camera
- Adjust the camera resolution if the keyboard doesn't fit well on your screen
