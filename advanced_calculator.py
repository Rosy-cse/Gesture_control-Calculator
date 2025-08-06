import cv2
import mediapipe as mp
import numpy as np
import time
import math
from collections import deque

class HandsFreeCalculator:
    def __init__(self):
        # MediaPipe setup
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Screen dimensions
        self.screen_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.screen_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Calculator setup
        self.expression = ""
        self.result = "0"
        self.history = deque(maxlen=10)
        self.angle_mode = "deg"  # "deg" for degrees, "rad" for radians
        
        # Button layout with trigonometry functions
        self.buttons = [
            ["C", "CE", "CH", "√"],
            ["sin", "cos", "tan", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", ".", "^", "="]
        ]
        
        # Layout dimensions - Calculator at top, result at bottom, description on right
        self.calculator_area_width = int(self.screen_width * 0.65)  # 65% for calculator area
        self.description_area_width = self.screen_width - self.calculator_area_width  # 35% for descriptions
        
        # Button dimensions - adjusted for top placement
        self.button_width = self.calculator_area_width // 5
        self.button_height = 60  # Fixed height for buttons
        self.calculator_area_height = len(self.buttons) * self.button_height + 40  # Space for all buttons
        
        # Result display at bottom
        self.result_area_height = 100
        self.result_area_y = self.screen_height - self.result_area_height - 10
        
        # Hover control variables
        self.hover_time = {}  # Track hover time for each button
        self.hover_threshold = 1.5  # Seconds to hover for activation
        self.current_hover = None
        self.hover_start_time = 0
        self.finger_positions = deque(maxlen=10)  # Smooth finger tracking
        
        # Visual feedback
        self.colors = {
            'primary': (70, 130, 180),      # Steel Blue
            'secondary': (100, 149, 237),   # Cornflower Blue
            'success': (34, 139, 34),       # Forest Green
            'warning': (255, 140, 0),       # Dark Orange
            'danger': (220, 20, 60),        # Crimson
            'text': (255, 255, 255),        # White
            'background': (30, 30, 30),     # Dark Gray
            'hover': (255, 215, 0),         # Gold
            'active': (0, 255, 127)         # Spring Green
        }
        
        # Setup button positions
        self.setup_button_positions()
        
        # Gesture control
        self.gesture_cooldown = 0.5  # Prevent rapid activations
        self.last_activation_time = 0
        
    def setup_button_positions(self):
        """Setup button positions and properties - Calculator at top"""
        self.button_positions = []
        start_x = 20  # Left margin
        start_y = 20  # Top margin
        
        for i, row in enumerate(self.buttons):
            for j, text in enumerate(row):
                x = start_x + j * self.button_width + self.button_width // 2
                y = start_y + i * self.button_height + self.button_height // 2
                
                button_type = self.get_button_type(text)
                self.button_positions.append({
                    'text': text,
                    'x': x,
                    'y': y,
                    'width': self.button_width - 10,
                    'height': self.button_height - 10,
                    'type': button_type,
                    'hover_progress': 0.0
                })
    
    def get_button_type(self, text):
        """Determine button type for styling"""
        if text in ['C', 'CE', 'CH']:
            return 'danger'
        elif text in ['+', '-', '*', '/', '^', '√']:
            return 'warning'
        elif text in ['sin', 'cos', 'tan']:
            return 'secondary'
        elif text == '=':
            return 'success'
        else:
            return 'primary'
    
    def smooth_finger_position(self, x, y):
        """Smooth finger position to reduce jitter"""
        self.finger_positions.append((x, y))
        if len(self.finger_positions) >= 3:
            avg_x = sum(pos[0] for pos in self.finger_positions) / len(self.finger_positions)
            avg_y = sum(pos[1] for pos in self.finger_positions) / len(self.finger_positions)
            return int(avg_x), int(avg_y)
        return x, y
    
    def detect_hover(self, finger_x, finger_y):
        """Detect which button the finger is hovering over"""
        current_time = time.time()
        
        # Check if finger is over any button
        hovered_button = None
        for i, button in enumerate(self.button_positions):
            if (button['x'] - button['width']//2 < finger_x < button['x'] + button['width']//2 and
                button['y'] - button['height']//2 < finger_y < button['y'] + button['height']//2):
                hovered_button = i
                break
        
        # Handle hover state changes
        if hovered_button != self.current_hover:
            # Reset all hover progress when switching buttons
            for button in self.button_positions:
                button['hover_progress'] = 0.0
            
            self.current_hover = hovered_button
            self.hover_start_time = current_time
        
        # Update hover progress for current button
        if self.current_hover is not None:
            hover_duration = current_time - self.hover_start_time
            progress = min(hover_duration / self.hover_threshold, 1.0)
            self.button_positions[self.current_hover]['hover_progress'] = progress
            
            # Activate button when hover is complete
            if (progress >= 1.0 and 
                current_time - self.last_activation_time > self.gesture_cooldown):
                self.activate_button(self.button_positions[self.current_hover]['text'])
                self.last_activation_time = current_time
                # Reset hover progress
                self.button_positions[self.current_hover]['hover_progress'] = 0.0
                self.hover_start_time = current_time
    
    def activate_button(self, text):
        """Activate button based on text"""
        try:
            if text == 'C':
                self.expression = ""
                self.result = "0"
            elif text == 'CE':
                if self.expression:
                    self.expression = self.expression[:-1]
                    if not self.expression:
                        self.result = "0"
            elif text == 'CH':  # Clear History
                self.history.clear()
                print("History cleared!")
            elif text == '=':
                if self.expression:
                    self.calculate()
            elif text in ['sin', 'cos', 'tan']:
                # Add trigonometry function with opening parenthesis
                self.expression += f"{text}("
                self.result = self.expression
            else:
                self.expression += text
                self.result = self.expression
        except Exception as e:
            print(f"Error activating button {text}: {e}")
    
    def calculate(self):
        """Calculate the mathematical expression with trigonometry support"""
        try:
            # Store original expression for history
            original_expr = self.expression
            
            # Prepare expression for evaluation
            expr = self.expression.replace('^', '**')
            
            # Handle square root
            expr = expr.replace('√', 'math.sqrt')
            
            # Handle trigonometry functions
            if any(func in expr for func in ['sin', 'cos', 'tan']):
                # Replace trig functions with math module equivalents
                if self.angle_mode == "deg":
                    # Convert degrees to radians for calculation
                    expr = expr.replace('sin(', 'math.sin(math.radians(')
                    expr = expr.replace('cos(', 'math.cos(math.radians(')
                    expr = expr.replace('tan(', 'math.tan(math.radians(')
                    
                    # Add extra closing parenthesis for radians conversion
                    # Count opening parentheses and add corresponding closing ones
                    expr = self.balance_parentheses_for_radians(expr)
                else:
                    # Use radians directly
                    expr = expr.replace('sin(', 'math.sin(')
                    expr = expr.replace('cos(', 'math.cos(')
                    expr = expr.replace('tan(', 'math.tan(')
            
            # Special handling for square root with number
            if '√' in self.expression and not any(func in self.expression for func in ['sin', 'cos', 'tan']):
                # Simple square root implementation
                sqrt_expr = self.expression.replace('√', '')
                if sqrt_expr.replace('.', '').replace('-', '').isdigit():
                    result = math.sqrt(abs(float(sqrt_expr)))
                else:
                    result = eval(expr)
            else:
                # Evaluate the expression
                result = eval(expr)
            
            # Format result
            if isinstance(result, float):
                if abs(result) < 1e-10:  # Handle very small numbers (essentially zero)
                    result = 0
                elif result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 8)
            
            # Add to history
            mode_indicator = f" ({self.angle_mode})" if any(func in original_expr for func in ['sin', 'cos', 'tan']) else ""
            self.history.append(f"{original_expr}{mode_indicator} = {result}")
            
            # Update display
            self.result = str(result)
            self.expression = str(result)
            
        except ZeroDivisionError:
            self.result = "Cannot divide by zero"
            self.expression = ""
        except ValueError as e:
            if "domain error" in str(e).lower():
                self.result = "Math domain error"
            else:
                self.result = "Invalid input"
            self.expression = ""
        except Exception as e:
            self.result = "Error"
            self.expression = ""
            print(f"Calculation error: {e}")
    
    def balance_parentheses_for_radians(self, expr):
        """Balance parentheses for radian conversion in trigonometry"""
        # This is a simple approach - count sin(, cos(, tan( and add extra closing parentheses
        trig_count = expr.count('sin(math.radians(') + expr.count('cos(math.radians(') + expr.count('tan(math.radians(')
        return expr + ')' * trig_count
    
    def draw_modern_button(self, frame, button, finger_x=None, finger_y=None):
        """Draw a modern-styled button with hover effects"""
        x, y = button['x'], button['y']
        width, height = button['width'], button['height']
        text = button['text']
        button_type = button['type']
        hover_progress = button['hover_progress']
        
        # Calculate button bounds
        x1, y1 = x - width//2, y - height//2
        x2, y2 = x + width//2, y + height//2
        
        # Base color based on button type
        base_color = self.colors[button_type]
        
        # Create hover effect
        if hover_progress > 0:
            # Blend base color with hover color
            hover_color = self.colors['hover']
            blended_color = tuple(
                int(base_color[i] * (1 - hover_progress) + hover_color[i] * hover_progress)
                for i in range(3)
            )
        else:
            blended_color = base_color
        
        # Draw button shadow
        shadow_offset = 3
        cv2.rectangle(frame, 
                     (x1 + shadow_offset, y1 + shadow_offset), 
                     (x2 + shadow_offset, y2 + shadow_offset), 
                     (0, 0, 0), -1)
        
        # Draw main button
        cv2.rectangle(frame, (x1, y1), (x2, y2), blended_color, -1)
        
        # Draw button border
        border_color = self.colors['text'] if hover_progress > 0.5 else (100, 100, 100)
        cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, 2)
        
        # Draw hover progress indicator
        if hover_progress > 0:
            progress_height = int(height * hover_progress)
            cv2.rectangle(frame, 
                         (x1 + 2, y2 - progress_height - 2), 
                         (x1 + 8, y2 - 2), 
                         self.colors['active'], -1)
        
        # Draw text
        font_scale = 1.0 if width > 80 else 0.7
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
        text_x = x - text_size[0] // 2
        text_y = y + text_size[1] // 2
        
        # Text shadow
        cv2.putText(frame, text, (text_x + 2, text_y + 2), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 3)
        # Main text
        cv2.putText(frame, text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, self.colors['text'], 2)
    
    def draw_result_display(self, frame):
        """Draw the result display at the bottom"""
        # Result display background at bottom
        result_x = 20
        result_y = self.result_area_y
        result_width = self.calculator_area_width - 40
        result_height = self.result_area_height - 20
        
        cv2.rectangle(frame, 
                     (result_x, result_y), 
                     (result_x + result_width, result_y + result_height), 
                     self.colors['background'], -1)
        cv2.rectangle(frame, 
                     (result_x, result_y), 
                     (result_x + result_width, result_y + result_height), 
                     self.colors['text'], 2)
        
        # Expression text (smaller, top of result area)
        if self.expression and self.expression != self.result:
            cv2.putText(frame, f"Expression: {self.expression}", 
                       (result_x + 10, result_y + 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
        
        # Result text (larger, center of result area)
        result_text = f"Result: {self.result}"
        font_scale = 1.2
        text_size = cv2.getTextSize(result_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 3)[0]
        
        # Adjust font size if text is too long
        while text_size[0] > result_width - 20 and font_scale > 0.5:
            font_scale -= 0.1
            text_size = cv2.getTextSize(result_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 3)[0]
        
        text_y = result_y + result_height - 25
        cv2.putText(frame, result_text, 
                   (result_x + 10, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, self.colors['text'], 3)
    
    def draw_history(self, frame):
        """Draw calculation history on the right side"""
        history_x = self.calculator_area_width + 10
        history_y = 20
        history_width = self.description_area_width - 30
        
        if not self.history:
            # Show "No History" message when history is empty
            cv2.rectangle(frame, (history_x, history_y), 
                         (history_x + history_width, history_y + 60), 
                         (50, 50, 50), -1)
            cv2.rectangle(frame, (history_x, history_y), 
                         (history_x + history_width, history_y + 60), 
                         self.colors['text'], 1)
            
            cv2.putText(frame, "History: (Empty)", (history_x + 5, history_y + 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.colors['warning'], 2)
            cv2.putText(frame, "Use CH to clear", (history_x + 5, history_y + 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.colors['text'], 1)
            return
        
        # Calculate history box height
        box_height = min(len(self.history) * 20 + 40, 200)
        
        # History background
        cv2.rectangle(frame, (history_x, history_y), 
                     (history_x + history_width, history_y + box_height), 
                     (50, 50, 50), -1)
        cv2.rectangle(frame, (history_x, history_y), 
                     (history_x + history_width, history_y + box_height), 
                     self.colors['text'], 1)
        
        # History title
        cv2.putText(frame, f"History ({len(self.history)}/10):", (history_x + 5, history_y + 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.colors['warning'], 2)
        
        # History items (show most recent first)
        for i, item in enumerate(reversed(list(self.history))):
            if i >= 8:  # Limit displayed items
                break
            y_pos = history_y + 40 + i * 20
            # Truncate long expressions for display
            display_item = item if len(item) <= 25 else item[:22] + "..."
            cv2.putText(frame, display_item, (history_x + 5, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, self.colors['text'], 1)
    
    def draw_instructions(self, frame):
        """Draw usage instructions on the right side below history"""
        instructions = [
            "HANDS-FREE CALC",
            "",
            "How to use:",
            "• Show index finger",
            "• Hover 1.5s to click",
            "• Trig in DEGREES",
            "",
            "Examples:",
            "• sin(30) = 0.5",
            "• cos(60) = 0.5", 
            "• tan(45) = 1",
            "",
            "Controls:",
            "• 'q' = quit",
            "• 'r' = toggle deg/rad",
            "• 'h' = clear history"
        ]
        
        inst_x = self.calculator_area_width + 10
        inst_y = 250  # Start below history
        inst_width = self.description_area_width - 30
        
        # Instructions background
        inst_height = len(instructions) * 18 + 20
        cv2.rectangle(frame, (inst_x, inst_y), 
                     (inst_x + inst_width, inst_y + inst_height), 
                     (40, 40, 40), -1)
        cv2.rectangle(frame, (inst_x, inst_y), 
                     (inst_x + inst_width, inst_y + inst_height), 
                     self.colors['text'], 1)
        
        for i, instruction in enumerate(instructions):
            y_pos = inst_y + 15 + i * 18
            
            if instruction == "HANDS-FREE CALC":
                color = self.colors['warning']
                font_scale = 0.6
                thickness = 2
            elif instruction in ["How to use:", "Examples:", "Controls:"]:
                color = self.colors['secondary']
                font_scale = 0.45
                thickness = 2
            elif instruction == "":
                continue
            else:
                color = self.colors['text']
                font_scale = 0.4
                thickness = 1
            
            cv2.putText(frame, instruction, (inst_x + 5, y_pos), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
        
        # Show current angle mode at bottom of instructions
        mode_y = inst_y + inst_height + 15
        mode_text = f"Mode: {self.angle_mode.upper()}"
        cv2.putText(frame, mode_text, (inst_x + 5, mode_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.colors['active'], 2)
    
    def get_finger_position(self, landmarks):
        """Get the index finger tip position"""
        if landmarks:
            # Index finger tip is landmark 8
            index_tip = landmarks[8]
            x = int(index_tip.x * self.screen_width)
            y = int(index_tip.y * self.screen_height)
            return self.smooth_finger_position(x, y)
        return None, None
    
    def run(self):
        """Main application loop"""
        print("Starting Hands-Free Gesture Calculator...")
        print("Show your index finger to the camera and hover over buttons to activate them!")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            # Draw UI elements in new layout
            self.draw_result_display(frame)    # Result at bottom
            self.draw_history(frame)           # History on right side
            self.draw_instructions(frame)      # Instructions on right side
            
            finger_x, finger_y = None, None
            
            # Process hand landmarks
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw hand landmarks
                    self.mp_draw.draw_landmarks(
                        frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(255, 0, 0), thickness=2)
                    )
                    
                    # Get finger position
                    finger_x, finger_y = self.get_finger_position(hand_landmarks.landmark)
                    
                    if finger_x and finger_y:
                        # Draw finger pointer
                        cv2.circle(frame, (finger_x, finger_y), 15, self.colors['active'], -1)
                        cv2.circle(frame, (finger_x, finger_y), 20, self.colors['text'], 2)
                        
                        # Detect hover
                        self.detect_hover(finger_x, finger_y)
            else:
                # No hand detected, reset hover state
                self.current_hover = None
                for button in self.button_positions:
                    button['hover_progress'] = 0.0
            
            # Draw all buttons (calculator at top)
            for button in self.button_positions:
                self.draw_modern_button(frame, button, finger_x, finger_y)
            
            # Show frame
            cv2.imshow('Hands-Free Trigonometry Calculator', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                # Toggle angle mode between degrees and radians
                self.angle_mode = "rad" if self.angle_mode == "deg" else "deg"
                print(f"Angle mode switched to: {self.angle_mode.upper()}")
            elif key == ord('h'):
                # Clear history with keyboard shortcut
                self.history.clear()
                print("History cleared via keyboard shortcut!")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        calculator = HandsFreeCalculator()
        calculator.run()
    except KeyboardInterrupt:
        print("\nApplication terminated by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cv2.destroyAllWindows()