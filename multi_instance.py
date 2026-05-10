#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multi-instance support for RTSP Camera Kit

This module allows spawning multiple independent application windows,
each with its own configuration for different use cases.

Usage:
    from multi_instance import spawn_window
    spawn_window(config_path="config_indoor.json")
    spawn_window(config_path="config_outdoor.json")
"""

import sys
import os
from typing import Optional

def spawn_window(config_path: Optional[str] = None, title: Optional[str] = None):
    """
    Spawn a new application window instance.
    
    Args:
        config_path: Path to config file. If None, uses default config.json
        title: Custom window title. If None, uses default
    """
    from PyQt5.QtWidgets import QApplication
    from main_window import MainWindow
    from config_loader import AppConfig, get_config_path
    
    if config_path is None:
        config_path = get_config_path()
    
    config = AppConfig.from_file(config_path)
    window = MainWindow(config)
    
    if title:
        window.setWindowTitle(title)
    
    return window


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="RTSP Camera Kit - Multi-instance RTSP Viewer")
    parser.add_argument("-c", "--config", dest="config_path", default=None,
                        help="Path to config file (default: config.json)")
    parser.add_argument("-t", "--title", dest="title", default=None,
                        help="Custom window title")
    
    args = parser.parse_args()
    
    app = QApplication(sys.argv)
    app.setApplicationName("RTSP Camera Kit")
    
    window = spawn_window(config_path=args.config_path, title=args.title)
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
