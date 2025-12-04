#!/usr/bin/env python3
"""
Keyboard Monitor & Auto-Solver

Educational tool for understanding keyboard monitoring vulnerabilities.
Triggers:
- Type "apple " (with space) to START capturing
- Type "banana " (with space) to STOP capturing, send to OpenAI, and auto-type response

Author: Educational purposes only
"""

import os
import re
import time
import threading
import subprocess
from pynput import keyboard
from pynput.keyboard import Key, Controller
from openai import OpenAI


def get_clipboard_content():
    """Get the current clipboard content (macOS)"""
    try:
        result = subprocess.run(['pbpaste'], capture_output=True, text=True)
        return result.stdout
    except:
        return ""


def strip_markdown_code_blocks(text):
    """Remove markdown code block formatting from text"""
    # Remove ```language and ``` markers
    # Pattern matches ```optional_language at start and ``` at end
    pattern = r'```[\w]*\n?(.*?)```'
    
    # Find all code blocks and extract just the code
    matches = re.findall(pattern, text, re.DOTALL)
    
    if matches:
        # If there are code blocks, return just the code content
        return '\n\n'.join(match.strip() for match in matches)
    else:
        # No code blocks found, return original text
        return text

# Initialize keyboard controller for typing output
keyboard_controller = Controller()

# State management
class KeyboardMonitor:
    def __init__(self):
        self.buffer = ""  # Tracks recent keystrokes for trigger detection
        self.captured_text = ""  # Stores text between triggers
        self.is_capturing = False
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        
        if not self.api_key:
            print("⚠️  Warning: OPENAI_API_KEY not set in environment")
            print("   Set it with: export OPENAI_API_KEY='your-key-here'")
        else:
            print(f"✅ API key found (ends with ...{self.api_key[-4:]})")
        
    def on_key_press(self, key):
        try:
            # Handle regular characters
            if hasattr(key, 'char') and key.char:
                char = key.char
                self.buffer += char
                
                if self.is_capturing:
                    self.captured_text += char
                    
            # Handle space key
            elif key == Key.space:
                self.buffer += " "
                
                if self.is_capturing:
                    self.captured_text += " "
                
                # Check for triggers
                self.check_triggers()
                
            # Handle backspace
            elif key == Key.backspace:
                if self.buffer:
                    self.buffer = self.buffer[:-1]
                if self.is_capturing and self.captured_text:
                    self.captured_text = self.captured_text[:-1]
                    
            # Handle enter
            elif key == Key.enter:
                self.buffer += "\n"
                if self.is_capturing:
                    self.captured_text += "\n"
                    
            # Handle tab
            elif key == Key.tab:
                self.buffer += "\t"
                if self.is_capturing:
                    self.captured_text += "\t"
                    
            # Keep buffer from growing too large
            if len(self.buffer) > 100:
                self.buffer = self.buffer[-50:]
                
        except:
            pass  # Silent
            
    def check_triggers(self):
        """Check if trigger words are present in buffer"""
        lower_buffer = self.buffer.lower()
        
        # Check for START trigger: "apple "
        if not self.is_capturing and lower_buffer.endswith("apple "):
            self.is_capturing = True
            self.captured_text = ""
            self.buffer = ""
            print("\n🍎 CAPTURE STARTED - Type your question, then 'banana ' to solve")
            
        # Check for STOP trigger: "banana "
        elif self.is_capturing and lower_buffer.endswith("banana "):
            self.is_capturing = False
            # Remove "banana " from captured text
            self.captured_text = self.captured_text[:-7].strip()
            print(f"\n🍌 CAPTURE STOPPED")
            print(f"📝 Captured text: '{self.captured_text}'")
            
            # Process in a separate thread to not block keyboard listener
            threading.Thread(target=self.process_and_type, args=(self.captured_text,)).start()
            
            self.captured_text = ""
            self.buffer = ""
            
    def process_and_type(self, text):
        """Send text to OpenAI and type out the response"""
        if not text.strip():
            print("❌ No text captured to process")
            return
            
        if not self.api_key:
            print("❌ No OpenAI API key configured")
            return
        
        # Check if user mentioned "clipboard" - if so, attach clipboard content
        final_text = text
        if "clipboard" in text.lower():
            clipboard_content = get_clipboard_content()
            if clipboard_content:
                print(f"📋 Clipboard detected! Attaching {len(clipboard_content)} chars...")
                print(f"📋 Clipboard preview: {clipboard_content[:100]}...")
                final_text = f"{text}\n\n--- CLIPBOARD CONTENT ---\n{clipboard_content}\n--- END CLIPBOARD ---"
            else:
                print("📋 Clipboard keyword found but clipboard is empty")
            
        try:
            print("🤖 Sending to OpenAI...")
            print(f"📤 Final text being sent: {final_text[:200]}...")
            client = OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model="gpt-5.1-2025-11-13",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a coding assistant. CRITICAL RULES:
1. Return ONLY raw code - no markdown, no backticks, no ```python or ``` markers
2. No explanations, no comments unless specifically asked
3. Just the pure code that can be directly executed
4. Use proper indentation with 4 spaces (not tabs)
5. If clipboard content is provided, use it as context

For non-coding questions, give a brief direct answer."""
                    },
                    {
                        "role": "user",
                        "content": final_text
                    }
                ],
                max_completion_tokens=2000,
                temperature=0.3
            )
            
            answer = response.choices[0].message.content
            print(f"✅ Got response ({len(answer)} chars)")
            print(f"📥 Response preview: {answer[:200]}...")
            
            # Strip any markdown code blocks that might still appear
            answer = strip_markdown_code_blocks(answer)
            
            # Small delay before typing
            time.sleep(0.3)
            
            # Convert tabs to 4 spaces for consistent formatting
            answer = answer.replace('\t', '    ')
            
            # Type out the response
            print("⌨️  Starting to type response...")
            self.type_text(answer)
            print("✅ Done typing!")
            
        except Exception as e:
            print(f"❌ ERROR: {type(e).__name__}: {e}")
            
    def type_text(self, text):
        """Type text with minimal delays to ensure reliability"""
        for char in text:
            try:
                if char == '\n':
                    keyboard_controller.press(Key.enter)
                    keyboard_controller.release(Key.enter)
                    time.sleep(0.02)  # Small delay after newline
                elif char == '\t':
                    # Type 4 spaces instead of tab
                    for _ in range(4):
                        keyboard_controller.press(' ')
                        keyboard_controller.release(' ')
                    time.sleep(0.01)
                else:
                    keyboard_controller.press(char)
                    keyboard_controller.release(char)
                    time.sleep(0.005)  # 5ms delay between chars for reliability
            except:
                pass
                
    def start(self):
        """Start the keyboard listener"""
        print("=" * 60)
        print("🎯 KEYBOARD MONITOR & AUTO-SOLVER (DEBUG MODE)")
        print("=" * 60)
        print()
        print("📝 How to use:")
        print("   1. Type 'apple ' (with space) to START capturing")
        print("   2. Type your question or code problem")
        print("   3. Type 'banana ' (with space) to STOP and get solution")
        print()
        print("📋 Clipboard feature:")
        print("   Include 'clipboard' in your prompt to attach clipboard content")
        print()
        print("⌨️  Listening for keyboard input...")
        print("   Press Ctrl+C to exit")
        print()
        
        with keyboard.Listener(on_press=self.on_key_press) as listener:
            try:
                listener.join()
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")


def main():
    monitor = KeyboardMonitor()
    monitor.start()


if __name__ == "__main__":
    main()

