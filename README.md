# 🌊 Underwater Debris Detection System

Professional-grade real-time detection system for monitoring marine debris using YOLOv8 AI.

## 📋 Overview

This project provides two sophisticated implementations for detecting and classifying underwater debris:

- **`Version1.py`** - Basic implementation with core detection and performance metrics
- **`Version2.py`** - Advanced version with severity classification and comprehensive analytics

Both systems use YOLOv8 (nano model) for real-time object detection with custom underwater debris mapping.

## ✨ Features

### Core Features
- ✅ Real-time video stream processing (30 FPS)
- ✅ YOLOv8 nano model auto-download on first run
- ✅ Multi-threaded processing for optimal performance
- ✅ Live performance monitoring (FPS, inference time, confidence)
- ✅ Beautiful dark-theme GUI with live graphs
- ✅ Support for multiple camera indices

### Advanced Features (update.py)
- 🔴 Severity classification (CRITICAL → SAFE)
- 📊 Comprehensive analytics dashboard
- 📈 Real-time detection logging
- �� 70+ debris category mapping
- 📉 Advanced metric tracking by type and severity
- 🔍 Underwater image enhancement

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- A connected camera/webcam
- Linux/Windows/macOS

### Step 1: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

Or manually install:
```bash
pip install ultralytics opencv-python numpy matplotlib pillow
```

### Step 2: Run the Application

**Basic Version:**
```bash
python version1.py
```

**Advanced Version (Recommended):**
```bash
python version2.py
```

## 📖 Usage Guide

### Starting Detection

1. Run the application: `python version2.py`
2. Wait for the YOLOv8 model to load (first run downloads ~35MB)
3. Click **"▶ START DETECTION"** button
4. System will connect to your camera automatically

### Interface Overview

#### Left Panel
- **Live Feed**: Real-time video with annotated detections
- **Performance Metrics**: FPS, object count, inference time, confidence
- **Status Indicator**: Shows system online/offline status

#### Right Panel
- **Detection Log**: Lists current detected objects with severity badges
- **Analytics Graphs**:
  - Processing Speed (FPS trend)
  - Objects Per Frame (bar chart)
  - Inference Time (latency trend)

### Controls

| Button | Action |
|--------|--------|
| ▶ START DETECTION | Begin camera monitoring |
| ⏹ STOP | Stop detection and close camera |
| Close Window | Graceful shutdown |

## 🎯 Debris Categories

### Severity Levels
- 🔴 **CRITICAL**: Major pollutants (E-waste, large furniture)
- 🔴 **HIGH**: Important debris (plastic bottles, metal objects)
- 🟡 **MEDIUM**: Moderate concern items
- 🟢 **LOW**: Minor items
- 🟢 **SAFE**: Natural objects (plants, organic matter)

### Mapped Categories

**Plastic Debris**
- Bottles, cups, toothbrushes, frisbees, sports balls

**Metal Debris**
- Utensils (fork, knife, spoon), scissors, clocks, hydrants

**E-Waste (CRITICAL)**
- Cell phones, laptops, keyboards, mice, remotes, TVs

**Glass/Ceramics**
- Wine glasses, vases, bowls, containers

**Textile/Fabric**
- Backpacks, handbags, ties, teddy bears, umbrellas

**Large Debris**
- Surfboards, skateboards, skis, snowboards, furniture

**Natural Objects (SAFE)**
- Plants, fruits, vegetables, organic matter

## 📊 Performance Metrics Explained

| Metric | Unit | Description |
|--------|------|-------------|
| **FPS** | Frames/sec | Processing speed - higher is better |
| **OBJECTS** | Count | Number of detections in current frame |
| **INFERENCE** | Milliseconds | AI model processing time per frame |
| **CONFIDENCE** | 0-1 | Average detection confidence score |
| **CRITICAL** | Count | High-priority detections (CRITICAL+HIGH) |
| **SESSION** | Count | Total detections since start |

## 🔧 Configuration

### Model Settings (in detection_loop)

```python
results = self.model(
    frame,
    conf=0.20,          # Confidence threshold (0.0-1.0)
    iou=0.45,          # Non-max suppression IoU threshold
    max_det=50,        # Maximum detections per frame
    device='cpu'       # Use 'cuda' for GPU acceleration
)[0]
```

### Camera Settings

```python
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)    # Resolution width
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)   # Resolution height
self.cap.set(cv2.CAP_PROP_FPS, 30)             # Target FPS
```

## 🚀 Performance Tips

1. **GPU Acceleration**: Change `device='cpu'` to `device='cuda'` for NVIDIA GPUs
2. **Resolution**: Lower resolution improves FPS on slower systems
3. **Confidence Threshold**: Increase from 0.20 to 0.30-0.40 to reduce false positives
4. **Max Detections**: Reduce `max_det` if processing is slow

## ❓ Troubleshooting

### Camera Not Found
```
Error: No camera detected!
```
**Solution:**
- Connect a USB camera/webcam
- Check camera permissions
- Run as administrator
- Try different camera indices (code tries 0-4)

### Low FPS Performance
**Solutions:**
- Reduce resolution to 320x240
- Increase confidence threshold
- Use GPU instead of CPU
- Close other applications
- Reduce max_det parameter

### Import Errors
```
ModuleNotFoundError: No module named 'ultralytics'
```
**Solution:**
```bash
pip install ultralytics opencv-python numpy matplotlib pillow
```

### Model Download Issues
- The model (~35MB) auto-downloads on first run
- Ensure internet connection is stable
- Check available disk space
- Model cached in `~/.yolov8/`

## 📈 System Requirements

### Minimum
- CPU: Dual-core 2.0 GHz
- RAM: 2GB
- Storage: 100MB free
- Camera: USB or built-in

### Recommended
- CPU: Quad-core 2.5+ GHz
- RAM: 4GB+
- GPU: NVIDIA with CUDA support (optional)
- Storage: 500MB free

## 📝 API Reference

### Main Class: AdvancedUnderwaterDebrisDetector

```python
class AdvancedUnderwaterDebrisDetector:
    # Core Methods
    def start()              # Start detection
    def stop()               # Stop detection
    def detection_loop()     # Main detection thread
    def update_ui()          # Update UI elements
    def update_graphs()      # Refresh analytics charts
```

### Key Attributes

```python
self.debris_categories   # 70+ object mappings
self.severity_colors     # Color scheme for severity levels
self.detection_history   # Deque of detection counts
self.fps_history        # FPS trend data
self.total_detections   # Session total count
```

## 🔐 Privacy & Licensing

- No data is stored or transmitted
- Local processing only
- YOLOv8 model: AGPL-3.0 License
- OpenCV: Apache 2.0 License

## 📞 Support

For issues or feature requests:
1. Check troubleshooting section above
2. Verify all dependencies are installed
3. Ensure camera is properly connected
4. Check system resources (RAM, CPU)

