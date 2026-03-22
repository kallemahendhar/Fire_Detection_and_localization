🔥 Fire Detection System

A PyQt5-based desktop application that uses YOLO (You Only Look Once) for real-time fire detection from multiple sources such as images, videos, webcam, and RTSP streams.

The system also provides instant alerts via Email and SMS when fire is detected, making it useful for surveillance and safety applications.

🚀 Features
📷 Detect fire in images
🎥 Process video files frame-by-frame
📸 Real-time detection using webcam
🌐 Support for RTSP (CCTV/live stream)
🔎 YOLO-based object detection with bounding boxes
🖥 User-friendly GUI built with PyQt5
📧 Email alerts with snapshot attachment
📱 SMS alerts using Twilio
🛠 Installation
1️⃣ Clone the Repository
git clone https://github.com/kallemahendhar/Fire_Detection_and_localization.git
cd Fire_Detection_and_localization
2️⃣ Create Virtual Environment (Recommended)
python -m venv venv
venv\Scripts\activate
3️⃣ Install Dependencies
pip install -r requirements.txt
📁 Project Structure
Fire_Detection_and_localization/
│
├── fire_detection_app.py   # Main application file
├── best.pt                 # YOLO trained model weights
├── requirements.txt        # Required libraries
├── README.md               # Project documentation
▶️ Running the Application

Run the application using:

python fire_detection_app.py
🎯 Usage
📷 Upload Image → Detect fire in an image
🎥 Upload Video → Analyze video frame-by-frame
📸 Start Webcam → Real-time detection via camera
🌐 Start RTSP Stream → Connect to CCTV/live feed
🛑 Stop Detection → Stop the process anytime
⚙️ Tech Stack
Python
PyQt5
YOLO (Ultralytics)
OpenCV
Twilio API
SMTP (Email alerts)
✍️ Author

Mahendhar Kallem
📧 kallemahendhar1311@gmail.com