"""
Virtual Camera Module for RTSP Camera Kit

This module provides virtual camera support for OBS Studio integration.
On Windows, when the application window is minimized, it can continue
feeding video to OBS via a virtual camera device.

Requirements for Windows Virtual Camera:
- OBS Studio with Virtual Camera support (built-in since OBS 28+)
- Or third-party virtual camera filter like 'IP Camera Adapter'

For cross-platform support:
- Linux: v4l2loopback device
- macOS: CamJoiner or similar
- Mobile: Not directly supported (requires native app)

Usage:
1. Install OBS Studio (includes virtual camera support)
2. Start OBS Virtual Camera from Tools menu or video controls
3. This application window can now be captured by OBS as a camera source
"""

import logging
import numpy as np

logger = logging.getLogger(__name__)

class VirtualCamera:
    """
    Virtual camera interface for feeding video to OBS or other capture tools.
    
    On Windows, when the main window is minimized, the video feed continues
    to be rendered internally and can be captured by OBS's Virtual Camera.
    
    Note: True virtual camera creation on Windows requires:
    - OBS Studio's built-in Virtual Camera, or
    - Third-party filter driver like 'DirectShow Virtual Camera'
    
    This class provides the framework and utilities for such integration.
    """
    
    def __init__(self, name: str = 'RTSP Camera Kit Virtual'):
        self.name = name
        self.active = False
        self._frame = None
        logger.info(f'VirtualCamera initialized: {self.name}')
    
    def start(self):
        """Start the virtual camera."""
        self.active = True
        logger.info(f'VirtualCamera started: {self.name}')
    
    def stop(self):
        """Stop the virtual camera."""
        self.active = False
        logger.info(f'VirtualCamera stopped: {self.name}')
    
    def write_frame(self, frame: np.ndarray):
        """
        Write a frame to the virtual camera.
        This frame will be available for capture by OBS Virtual Camera
        when this application's window is captured.
        """
        self._frame = frame.copy()
    
    def read_frame(self) -> np.ndarray:
        """Read the current frame from the virtual camera."""
        return self._frame
    
    def is_active(self) -> bool:
        """Check if virtual camera is active."""
        return self.active


def get_virtual_camera_info() -> dict:
    """
    Get information about available virtual camera options.
    
    Returns:
        dict: Information about virtual camera setup
    """
    return {
        'windows': {
            'obs_virtual_camera': 'OBS Studio 28+ includes built-in virtual camera support. '
                                   'Enable it via Tools menu > Start Virtual Camera, '
                                   'then capture this application window in OBS.',
            'third_party': [
                'IP Camera Adapter (free): https://ipcameraadapter.com/',
                'MagicCamera',
                'Snap Camera (for Snapchat effects)'
            ]
        },
        'linux': {
            'v4l2loopback': 'Load v4l2loopback kernel module and use ffmpeg to pipe frames. '
                            'Commands:\n'
                            '  sudo modprobe v4l2loopback devices=1\n'
                            '  ffmpeg -i input.mp4 -vf format=yuv420p -f v4l2 /dev/video0'
        },
        'macos': {
            'camjoiner': 'Use CamJoiner to combine video sources.',
            'OBS': 'OBS on macOS also supports virtual camera.'
        }
    }


def create_virtual_camera_config() -> dict:
    """
    Create a default virtual camera configuration.
    """
    return {
        'enabled': True,
        'name': 'RTSP Camera Kit',
        'capture_window': True,
        'minimized_feed': True,
        'format': 'BGR24',
        'fps': 30
    }
