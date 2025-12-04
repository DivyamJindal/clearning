# Keyboard Monitor & Auto-Solver

> ⚠️ **Educational Purpose Only**: This tool is designed to understand keyboard monitoring vulnerabilities for the purpose of building defenses against them.

## What It Does

This script monitors keyboard input and uses trigger words to capture text, send it to OpenAI, and automatically type out the response.

### Triggers
- **Start Capture**: Type `apple ` (with space)
- **Stop & Solve**: Type `banana ` (with space)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key

```bash
export OPENAI_API_KEY='your-api-key-here'
```

### 3. Grant Accessibility Permissions (macOS)

On macOS, you need to grant accessibility permissions for keyboard monitoring:

1. Go to **System Preferences** → **Security & Privacy** → **Privacy** → **Accessibility**
2. Add your terminal app (Terminal, iTerm2, etc.) or Python to the list
3. You may also need to add it under **Input Monitoring**

### 4. Run the Script

```bash
python keyboard_solver.py
```

## Usage Example

1. Start the script
2. Open any text editor, IDE, or browser
3. Type: `apple ` (starts capturing)
4. Type your question: `Write a Python function to find the factorial of a number`
5. Type: `banana ` (stops capturing and sends to OpenAI)
6. Wait for the response to be automatically typed out

## How It Works

1. **Keyboard Listener**: Uses `pynput` to monitor all keyboard events
2. **Buffer Management**: Maintains a rolling buffer to detect trigger words
3. **Capture Mode**: When "apple " is detected, starts capturing all keystrokes
4. **Processing**: When "banana " is detected, sends captured text to OpenAI
5. **Auto-Typing**: Uses keyboard simulation to type out the response character by character

## Security Considerations

This demonstrates several security vulnerabilities:
- Global keyboard monitoring
- Trigger-based activation (hard to detect)
- Automated input injection

Use this knowledge to build better proctoring and security systems!

## Troubleshooting

### "No OpenAI API key configured"
Make sure you've exported the API key in your current terminal session.

### Keyboard not being captured
On macOS, ensure accessibility permissions are granted.

### Response not typing
Some applications may block simulated keyboard input. Try a basic text editor first.

