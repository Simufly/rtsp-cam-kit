import cv2
import numpy as np
from PyQt5.QtWidgets import QLabel, QMessageBox
from PyQt5.QtCore import QTimer, pyqtSignal, Qt
from PyQt5.QtGui import QImage, QPixmap
import threading
import time
import logging

logger = logging.getLogger(__name__)

class VideoFrame:
    def __init__(self):
        self.frame = None
        self.timestamp = 0
        self.frame_count = 0

class RTSPStreamWidget(QLabel):
    connection_lost = pyqtSignal(str)
    connection_restored = pyqtSignal(str)
    
    def __init__(self, stream_config, window_config, parent=None):
        super().__init__(parent)
        self.stream_config = stream_config
        self.window_config = window_config
        self.stream_name = stream_config.name
        
        self.cap = None
        self.thread = None
        self.running = False
        self.frame_lock = threading.Lock()
        self.current_frame = None
        
        self.fps = 0
        self.frame_count = 0
        self.last_fps_time = time.time()
        
        self.setup_ui()
        self.start_capture()
    
    def setup_ui(self):
        self.setMinimumSize(self.window_config.width, self.window_config.height)
        self.setStyleSheet('background-color: black;')
        self.setAlignment(Qt.AlignCenter)
        self.setText('Connecting to ' + self.stream_name + '...')
    
    def build_rtsp_url(self) -> str:
        url = self.stream_config.url
        if self.stream_config.has_auth:
            if '://' in url:
                protocol, rest = url.split('://', 1)
                auth_url = '{}://{}:{}@{}'.format(
                    protocol,
                    self.stream_config.username,
                    self.stream_config.password,
                    rest
                )
                return auth_url
        return url
    
    def start_capture(self):
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
    
    def stop_capture(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def _capture_loop(self):
        rtsp_url = self.build_rtsp_url()
        logger.info(f'[{self.stream_name}] Opening RTSP stream: {rtsp_url}')
        
        self.cap = cv2.VideoCapture(rtsp_url)
        
        if not self.cap.isOpened():
            logger.error(f'[{self.stream_name}] Failed to open RTSP stream')
            self.connection_lost.emit(self.stream_name)
            self.running = False
            return
        
        logger.info(f'[{self.stream_name}] Stream connected successfully')
        self.connection_restored.emit(self.stream_name)
        
        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                logger.warning(f'[{self.stream_name}] Stream read failed, reconnecting...')
                self.cap.release()
                time.sleep(2)
                self.cap = cv2.VideoCapture(rtsp_url)
                if not self.cap.isOpened():
                    logger.error(f'[{self.stream_name}] Reconnection failed')
                    self.connection_lost.emit(self.stream_name)
                    break
                self.connection_restored.emit(self.stream_name)
                continue
            
            with self.frame_lock:
                self.current_frame = frame.copy()
                self.frame_count += 1
            
            if time.time() - self.last_fps_time >= 1.0:
                self.fps = self.frame_count
                self.frame_count = 0
                self.last_fps_time = time.time()
    
    def update_frame(self):
        with self.frame_lock:
            if self.current_frame is None:
                return
            frame = self.current_frame.copy()
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        
        scaled_pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(scaled_pixmap)
        
        if self.window_config.fps_display:
            self.setWindowTitle(f'{self.stream_name} - FPS: {self.fps}')
    
    def closeEvent(self, event):
        self.stop_capture()
        super().closeEvent(event)
