import sys
import cv2
import numpy as np
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from twilio.rest import Client
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
                             QHBoxLayout, QFileDialog, QLineEdit, QMessageBox)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import QTimer, Qt
from ultralytics import YOLO

# Email setup
EMAIL_SENDER = "mittapallidileep59@gmail.com"
EMAIL_PASSWORD = "hvcd lgrz ulfm zfgx"
EMAIL_RECEIVERS = [# Your Emails where you need to get alerts
    "kallemahendhar1311@gmail.com"
]

# Twilio setup
TWILIO_SID = "Your Twilio SID"
TWILIO_AUTH_TOKEN = "Your Twilio Auth Token"
TWILIO_PHONE_NUMBER = "Your Twilio mobile number"  
ALERT_PHONE_NUMBERS = [#Your mobile numbers where you need to get alerts
    "+919052452296",
    "+919949949188",
    "+919494452256"
]

model = YOLO("best.pt")# Load your model
FIRE_CLASS_ID = 0

class FireDetectionApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔥 Fire Detection System")
        self.setGeometry(100, 100, 1400, 850)
        self.setStyleSheet("background-color: #e6f2ff;")

        self.title_label = QLabel("🔥 Fire Detection System", self)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #004080; margin: 10px;")

        self.upload_image_btn = QPushButton("📷 Upload Image")
        self.upload_video_btn = QPushButton("🎥 Upload Video")
        self.start_webcam_btn = QPushButton("📸 Start Webcam")
        self.rtsp_input = QLineEdit()
        self.rtsp_input.setPlaceholderText("Enter RTSP link...")
        self.start_rtsp_btn = QPushButton("🌐 Start RTSP Stream")
        self.stop_btn = QPushButton("🛑 Stop Detection")

        button_style = """
            QPushButton {
                background-color: #66ccff;
                color: black;
                border-radius: 10px;
                padding: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3399ff;
            }
            QLineEdit {
                padding: 8px;
                font-size: 16px;
                border: 2px solid #99ccff;
                border-radius: 8px;
                background-color: #ffffff;
            }
        """
        self.upload_image_btn.setStyleSheet(button_style)
        self.upload_video_btn.setStyleSheet(button_style)
        self.start_webcam_btn.setStyleSheet(button_style)
        self.start_rtsp_btn.setStyleSheet(button_style)
        self.rtsp_input.setStyleSheet(button_style)

        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6666;
                color: white;
                border-radius: 10px;
                padding: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff3333;
            }
        """)

        self.image_label = QLabel(self)
        self.image_label.setFixedSize(1100, 700)
        self.image_label.setStyleSheet("border: 3px solid #66ccff; border-radius: 12px; background-color: white;")

        button_layout = QVBoxLayout()
        button_layout.addWidget(self.upload_image_btn)
        button_layout.addWidget(self.upload_video_btn)
        button_layout.addWidget(self.start_webcam_btn)
        button_layout.addWidget(self.rtsp_input)
        button_layout.addWidget(self.start_rtsp_btn)
        button_layout.addStretch()

        sidebar = QWidget()
        sidebar.setLayout(button_layout)
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("background-color: #cce6ff; border-radius: 12px; padding: 10px;")

        right_layout = QVBoxLayout()
        right_layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
        right_layout.addWidget(self.stop_btn, alignment=Qt.AlignCenter)

        top_layout = QHBoxLayout()
        top_layout.addWidget(sidebar)
        top_layout.addLayout(right_layout)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.title_label)
        main_layout.addLayout(top_layout)
        self.setLayout(main_layout)

        self.upload_image_btn.clicked.connect(self.upload_image)
        self.upload_video_btn.clicked.connect(self.upload_video)
        self.start_webcam_btn.clicked.connect(self.start_webcam)
        self.start_rtsp_btn.clicked.connect(self.start_rtsp)
        self.stop_btn.clicked.connect(self.stop_detection)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.cap = None
        self.last_email_time = 0

    def show_popup(self, title, message, icon=QMessageBox.Information):
        msg = QMessageBox()
        msg.setIcon(icon)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.exec_()

    def upload_image(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_name:
            frame = cv2.imread(file_name)
            self.detect_and_display(frame)

    def upload_video(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open Video", "", "Video Files (*.mp4 *.avi *.mov)")
        if file_name:
            self.cap = cv2.VideoCapture(file_name)
            self.timer.start(30)

    def start_webcam(self):
        self.cap = cv2.VideoCapture(0)
        self.timer.start(30)

    def start_rtsp(self):
        rtsp_link = self.rtsp_input.text()
        if not rtsp_link.startswith("rtsp://"):
            self.show_popup("Invalid RTSP Link", "Please enter a valid RTSP link starting with rtsp://", QMessageBox.Warning)
            return
        self.cap = cv2.VideoCapture(rtsp_link)
        self.timer.start(30)

    def stop_detection(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        self.timer.stop()
        self.image_label.clear()
        self.show_popup("Detection Stopped", "Video/Stream detection has been stopped.", QMessageBox.Information)

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            self.detect_and_display(frame)
        else:
            self.cap.release()
            self.timer.stop()

    def detect_and_display(self, frame):
        results = model(frame, verbose=False)[0]
        fire_detected = False

        for box in results.boxes:
            class_id = int(box.cls[0].item())
            conf = box.conf[0].item()
            if class_id == FIRE_CLASS_ID and conf >= 0.4:
                fire_detected = True
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 2)

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resized_frame = cv2.resize(frame, (self.image_label.width(), self.image_label.height()), interpolation=cv2.INTER_AREA)

        h, w, ch = resized_frame.shape
        bytes_per_line = ch * w
        convert_to_qt = QImage(resized_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(convert_to_qt)
        self.image_label.setPixmap(pixmap)

        if fire_detected:
            self.send_email_with_image(frame)

    def send_email_with_image(self, frame):
        if time.time() - self.last_email_time < 10:
            return

        filename = "fire_detected.jpg"
        cv2.imwrite(filename, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        time.sleep(1)

        for recipient in EMAIL_RECEIVERS:
            msg = MIMEMultipart()
            msg["From"] = EMAIL_SENDER
            # msg["To"] = ", ".join(EMAIL_RECEIVERS)
            msg["To"] = recipient
            msg["Subject"] = f"🔥 Fire Alert Detected at {time.strftime('%Y-%m-%d %H:%M:%S')}"
            msg.add_header("Reply-To", EMAIL_SENDER)

            body = "Fire detected by system. Please check the attached image."
            msg.attach(MIMEText(body, "plain"))

            with open(filename, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename= {filename}")
                msg.attach(part)

            try:
                server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.sendmail(EMAIL_SENDER, EMAIL_RECEIVERS, msg.as_string())
                print("✅ Email sent successfully!")
                server.quit()
            except Exception as e:
                print(f"❌ Failed to send email: {e}")
        self.last_email_time = time.time()
        self.send_sms_alert() 

    def send_sms_alert(self):
        try:
            client = Client(TWILIO_SID, TWILIO_AUTH_TOKEN)
            message_body = "🔥 Fire detected! Please check your email for more details."

            for number in ALERT_PHONE_NUMBERS:
                client.messages.create(
                    body=message_body,
                    from_=TWILIO_PHONE_NUMBER,
                    to=number
                )
            print("✅ SMS alert sent successfully!")
        except Exception as e:
            print(f"❌ Failed to send SMS alert: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FireDetectionApp()
    window.show()

    sys.exit(app.exec_())
