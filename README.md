# RTSP Camera Kit

A multi-instance RTSP real-time video display application with OBS Studio integration support.

## Features

- **Multi-stream support**: Display multiple RTSP streams simultaneously in a grid layout
- **External configuration**: All streams, URLs, and credentials managed via `config.json`
- **OBS Studio integration**: Designed for window capture by OBS Virtual Camera
- **Minimized operation**: Continues streaming when window is minimized (for virtual camera capture)
- **Real-time FPS display**: Shows live frame rate for each stream
- **Cross-platform**: Works on Windows, Linux, and macOS

## Architecture

```
rtsp-cam-kit/
  main.py              # Application entry point
  main_window.py       # Main application window (PyQt5)
  stream_widget.py     # Individual RTSP stream display widget
  config_loader.py     # Configuration file parser
  virtual_camera.py    # Virtual camera utilities for OBS integration
  config.json          # External configuration file
  requirements.txt     # Python dependencies
  README.md            # This file
```

### Components

- **config_loader.py**: Loads and parses `config.json`, provides `AppConfig`, `StreamConfig`, `WindowConfig` classes
- **stream_widget.py**: Qt widget that captures and displays a single RTSP stream using OpenCV
- **main_window.py**: Main window with grid layout, menu bar, status bar, and stream management
- **virtual_camera.py**: Utilities for OBS virtual camera integration on Windows

## Installation

```bash
pip install -r requirements.txt
```

### Requirements

- Python 3.8+
- OpenCV (`opencv-python`)
- PyQt5
- NumPy

## Configuration

Edit `config.json` to add your RTSP streams:

```json
{
    "streams": [
        {
            "name": "Camera 1",
            "url": "rtsp://192.168.1.100:554/stream",
            "username": "admin",
            "password": "password",
            "enabled": true
        }
    ],
    "window": {
        "default_width": 640,
        "default_height": 480,
        "fps_display": true
    },
    "logging": {
        "level": "INFO"
    }
}
```

### Stream Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Display name for the stream |
| `url` | string | RTSP URL |
| `username` | string | RTSP auth username (optional) |
| `password` | string | RTSP auth password (optional) |
| `enabled` | boolean | Whether stream is active |

## Usage

```bash
python main.py
```

## Testing with Public Streams

The default `config.json` includes the Big Buck Bunny test stream:

- URL: `rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov`
- No authentication required

### Other Public RTSP Test Streams

- **Big Buck Bunny**: `rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov`
- **Elephants Dream**: `rtsp://wowzaec2demo.streamlock.net/vod/mp4:ElephantsDream_115k.mov`
- **Test Stream**: `rtsp://localhost:8554/stream` (requires local RTSP server)

## OBS Studio Integration

### Windows - OBS Virtual Camera

1. Install OBS Studio 28 or later
2. Start this application: `python main.py`
3. In OBS, add a new **Window Capture** source
4. Select the RTSP Camera Kit window
5. Or enable **Start Virtual Camera** in OBS and capture directly

### Linux - v4l2loopback

```bash
sudo modprobe v4l2loopback devices=1
ffmpeg -i <input> -vf format=yuv420p -f v4l2 /dev/video0
```

### macOS

OBS for macOS supports virtual camera. Enable it from the video controls.

## Cross-Platform Considerations

| Platform | Virtual Camera | Notes |
|----------|----------------|-------|
| Windows | OBS Virtual Camera | Recommended |
| Linux | v4l2loopback | Requires kernel module |
| macOS | OBS Virtual Camera | Built-in OBS support |

### Mobile (Future)

For mobile platforms, consider:
- **Flutter**: Cross-platform UI with platform channels for RTSP
- **Kivy**: Python-based UI framework
- **Native apps**: iOS/Android RTSP players with native camera APIs

## Development

### Running from Source

```bash
git clone <repository>
cd rtsp-cam-kit
pip install -r requirements.txt
python main.py
```

### Project Structure

```
rtsp-cam-kit/
  main.py           - Entry point
  main_window.py   - Main window class
  stream_widget.py - Stream display widget
  config_loader.py - Config parser
  virtual_camera.py - OBS integration utilities
  config.json      - Stream configuration
```

## Troubleshooting

### Stream fails to connect

1. Check URL format: `rtsp://host:port/path`
2. Verify network connectivity
3. Check firewall settings for RTSP port (typically 554)
4. Try with a public test stream first

### OBS cannot capture window

1. Ensure OBS is running
2. Add Window Capture source in OBS
3. Select the RTSP Camera Kit window
4. Or use OBS Virtual Camera mode

### High CPU usage

- Reduce number of simultaneous streams
- Lower resolution in `config.json`
- Use hardware-accelerated decoding if available

## License

MIT License

