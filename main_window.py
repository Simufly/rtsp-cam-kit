import sys
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QScrollArea,
                             QGridLayout, QGroupBox, QStatusBar, QMenuBar, QMenu, QAction)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QIcon, QCloseEvent

from config_loader import AppConfig, get_config_path
from stream_widget import RTSPStreamWidget

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    def __init__(self, config: AppConfig):
        super().__init__()
        self.config = config
        self.stream_widgets = {}
        
        self.init_ui()
        self.create_menu()
        
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_all_frames)
        self.update_timer.start(30)
        
        logger.info('Application started')
    
    def init_ui(self):
        self.setWindowTitle('RTSP Camera Kit')
        self.setGeometry(100, 100, 800, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        self.stream_container = QScrollArea()
        self.stream_container.setWidgetResizable(True)
        self.stream_container.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.stream_container.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self.stream_grid = QWidget()
        self.grid_layout = QGridLayout(self.stream_grid)
        self.stream_container.setWidget(self.stream_grid)
        
        main_layout.addWidget(self.stream_container)
        
        self.statusBar().showMessage('Ready')
        
        self.load_streams()
    
    def create_menu(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu('File')
        
        reload_action = QAction('Reload Config', self)
        reload_action.triggered.connect(self.reload_config)
        file_menu.addAction(reload_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        view_menu = menubar.addMenu('View')
        
        self.toolbar_action = QAction('Toggle Toolbar', self)
        self.toolbar_action.triggered.connect(self.toggle_toolbar)
        view_menu.addAction(self.toolbar_action)
    
    def load_streams(self):
        for stream_config in self.config.streams:
            if not stream_config.enabled:
                continue
            
            if stream_config.name in self.stream_widgets:
                continue
            
            widget = RTSPStreamWidget(stream_config, self.config.window)
            widget.connection_lost.connect(self.on_connection_lost)
            widget.connection_restored.connect(self.on_connection_restored)
            
            row = len(self.stream_widgets) // 2
            col = len(self.stream_widgets) % 2
            self.grid_layout.addWidget(widget, row, col)
            
            self.stream_widgets[stream_config.name] = widget
            
            logger.info(f'Loaded stream: {stream_config.name}')
    
    def update_all_frames(self):
        for widget in self.stream_widgets.values():
            widget.update_frame()
    
    def on_connection_lost(self, stream_name: str):
        self.statusBar().showMessage(f'Connection lost: {stream_name}', 3000)
        logger.warning(f'Connection lost: {stream_name}')
    
    def on_connection_restored(self, stream_name: str):
        self.statusBar().showMessage(f'Connection restored: {stream_name}', 3000)
        logger.info(f'Connection restored: {stream_name}')
    
    def reload_config(self):
        logger.info('Reloading configuration...')
        
        for widget in self.stream_widgets.values():
            widget.stop_capture()
        
        self.stream_widgets.clear()
        
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.config = AppConfig.from_file(get_config_path())
        self.load_streams()
    
    def closeEvent(self, event: QCloseEvent):
        logger.info('Application closing...')
        for widget in self.stream_widgets.values():
            widget.stop_capture()
        event.accept()

def main():
    app = QApplication(sys.argv)
    app.setApplicationName('RTSP Camera Kit')
    
    config = AppConfig.from_file(get_config_path())
    
    window = MainWindow(config)
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
