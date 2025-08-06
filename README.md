# ***Hands-Free Gesture Calculator with Hover Control***

# ***Code***

###### 

###### **Here are the key features:**



🎯 Hands-Free Control Features:

Hover-Based Activation:

🟢Simply hover your index finger over any button for 1.5 seconds

🟢Visual progress indicator shows activation progress

🟢No clicking, pinching, or mouse needed

Smooth Gesture Recognition:

🟢Finger position smoothing to reduce jitter

🟢Index finger tip tracking for precise control

🟢Real-time hand landmark visualization



🎨 Modern UI Features:



Visual Feedback:

Modern button styling with shadows and gradients

Hover effects with color transitions

Progress bars showing activation status

Real-time finger pointer visualization

Display System:

Large result display with auto-scaling text

Expression preview showing current input

Calculation history (last 5 calculations)

On-screen instructions



🧮 Calculator Functions:

Basic operations: +, -, \*, /

Advanced functions: Square root (√), Power (^)

Clear functions: C (clear all), CE (clear entry)

Error handling for invalid expressions



###### 📋 **Installation \& Setup:**



**Required Libraries:**

bash

pip install opencv-python mediapipe numpy

Save the code as:

hands\_free\_calculator.py



**Run the program:**

bash

python hands\_free\_calculator.py



**🎮 How to Use:**



Start the program - Your webcam will activate

Show your hand to the camera with index finger extended

Hover over buttons - Keep your finger over a button for 1.5 seconds

Watch the progress bar - Green bar on the left shows activation progress

Button activates automatically when hover is complete

Press 'q' to quit the application



🔧 Key Technical Improvements:

Gesture Control:

Hover threshold: 1.5 seconds (adjustable)

Cooldown period: 0.5 seconds between activations

Smooth tracking: 10-point moving average for stability

Visual feedback: Real-time progress indicators

Performance Optimizations:

Efficient hand detection with MediaPipe

Smooth animations and transitions

Responsive UI that adapts to different screen sizes

Error handling for robust operation



🎯 Advantages:

Completely hands-free - No physical contact needed

More intuitive - Natural pointing and hovering

Better accuracy - Reduced false activations

Visual feedback - Always know what's happening

Modern interface - Professional appearance

Calculation history - Track your calculations

Robust error handling - Handles edge cases



📱 System Requirements:

Python 3.7+

Webcam/Camera

Good lighting for hand detection

Stable hand positioning

The calculator is now completely hands-free and uses natural hover gestures for control. The visual feedback system ensures you always know when a button is about to be activated, making it much more user-friendly and accessible!





🧮 New Trigonometry Features:

Trigonometric Functions:

sin - Sine function

cos - Cosine function

tan - Tangent function

Automatic parenthesis handling for trig functions

Angle Mode Support:

Degrees mode (default) - sin(30) = 0.5

Radians mode - sin(π/6) = 0.5

Toggle with 'r' key during operation

Visual indicator shows current mode



🗂️ Enhanced History Management:

Clear History Options:

CH button - Clear History via gesture control

'h' key - Keyboard shortcut to clear history

Visual feedback when history is cleared

Empty state display when history is cleared

Improved History Display:

Counter showing current entries (e.g., "History: 3/10")

Angle mode indicators in history entries



🎯 Button Layout Changes:

New Button Grid:

\[C]  \[CE] \[CH] \[√ ]

\[sin]\[cos]\[tan]\[/ ]

\[7]  \[8]  \[9]  \[\* ]

\[4]  \[5]  \[6]  \[- ]

\[1]  \[2]  \[3]  \[+ ]

\[0]  \[.]  \[^]  \[= ]



Button Functions:

C - Clear all

CE - Clear entry (backspace)

CH - Clear History (NEW!)



###### ⌨️ Keyboard Controls:



'q' - Quit application

'r' - Toggle between degrees/radians mode

'h' - Clear history quickly



