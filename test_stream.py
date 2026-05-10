#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for RTSP Camera Kit

Usage:
    python test_stream.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from config_loader import AppConfig, get_config_path, StreamConfig, WindowConfig

def test_config_loading():
    print("Testing configuration loading...")
    config_path = get_config_path()
    print(f"Config path: {config_path}")
    config = AppConfig.from_file(config_path)
    print(f"Loaded {len(config.streams)} stream(s)")
    for stream in config.streams:
        print(f"  - {stream.name}: {stream.url}")
    print("Configuration loading test PASSED")

def test_stream_config():
    print("Testing StreamConfig class...")
    stream = StreamConfig(name="Test", url="rtsp://test.com/stream", username="u", password="p")
    assert stream.has_auth == True
    stream2 = StreamConfig(name="Public", url="rtsp://public.com/stream")
    assert stream2.has_auth == False
    print("StreamConfig test PASSED")

def test_window_config():
    print("Testing WindowConfig class...")
    window = WindowConfig(width=800, height=600, fps_display=False)
    assert window.width == 800
    window_default = WindowConfig()
    assert window_default.width == 640
    print("WindowConfig test PASSED")

if __name__ == '__main__':
    try:
        test_config_loading()
        test_stream_config()
        test_window_config()
        print("\n" + "="*50)
        print("ALL TESTS PASSED!")
        print("="*50)
    except Exception as e:
        print(f"TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
