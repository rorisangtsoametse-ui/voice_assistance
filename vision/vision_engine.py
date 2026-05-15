import cv2
import os
from utils.logger import logger
try:
    import pytesseract
except ImportError:
    pytesseract = None

class VisionManager:
    def __init__(self):
        self.cap = None
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        except:
            self.face_cascade = None
        self.qr_detector = cv2.QRCodeDetector()

    def start_camera(self):
        if self.cap is None or not self.cap.isOpened():
            try:
                self.cap = cv2.VideoCapture(0)
            except:
                self.cap = None

    def stop_camera(self):
        if self.cap:
            self.cap.release()
            self.cap = None
            cv2.destroyAllWindows()

    def detect_faces(self):
        self.start_camera()
        if not self.cap or not self.cap.isOpened(): return 0
        ret, frame = self.cap.read()
        if not ret or self.face_cascade is None:
            self.stop_camera()
            return 0
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        self.stop_camera()
        return len(faces)

    def scan_qr(self):
        self.start_camera()
        if not self.cap: return "Camera unavailable."
        ret, frame = self.cap.read()
        if ret:
            data, _, _ = self.qr_detector.detectAndDecode(frame)
            self.stop_camera()
            if data: return f"QR Code: {data}"
        self.stop_camera()
        return "No QR detected."

    def read_text(self):
        if not pytesseract: return "OCR not installed."
        self.start_camera()
        ret, frame = self.cap.read()
        if ret:
            text = pytesseract.image_to_string(frame)
            self.stop_camera()
            return f"I read: {text}" if text.strip() else "No text found."
        self.stop_camera()
        return "Camera error."

    def login_with_face(self):
        return self.detect_faces() > 0
