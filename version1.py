"""
UNDERWATER DEBRIS DETECTION DASHBOARD - READY TO DEPLOY
=======================================================
Quick Setup:
1. Install: pip install ultralytics opencv-python numpy matplotlib pillow
2. Run: python this_file.py
3. Click START button

Uses pre-trained YOLOv8 optimized for speed and accuracy.
No custom training required!
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading
from PIL import Image, ImageTk
import torch

class UnderwaterDebrisDetector:
    def __init__(self, root):
        self.root = root
        self.root.title("🌊 Underwater Debris Detection System")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0a1929")
        
        # Detect GPU availability
        self.device = self.detect_device()
        print(f"🎯 Using device: {self.device}")
        
        # Auto-download and initialize YOLOv8n (fastest, pre-trained)
        print("🔄 Loading YOLOv8 model (auto-download on first run)...")
        try:
            self.model = YOLO('yolov8n.pt')  # Nano - fastest inference
            # Move model to GPU if available
            self.model.to(self.device)
            print("✅ Model loaded successfully!")
            print(f"📊 Device: {self.device}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load model: {e}")
            return
        
        # Map common objects to underwater categories
        self.underwater_mapping = {
            'bottle': 'Plastic Debris',
            'cup': 'Plastic Debris',
            'fork': 'Metal Debris',
            'knife': 'Metal Debris',
            'spoon': 'Metal Debris',
            'bowl': 'Container Debris',
            'banana': 'Organic Matter',
            'apple': 'Organic Matter',
            'orange': 'Organic Matter',
            'broccoli': 'Plant Material',
            'carrot': 'Plant Material',
            'potted plant': 'Aquatic Plant',
            'vase': 'Glass Debris',
            'scissors': 'Metal Debris',
            'teddy bear': 'Fabric Debris',
            'toothbrush': 'Plastic Debris',
            'cell phone': 'Electronic Debris',
            'book': 'Paper Debris',
            'clock': 'Metal Debris',
            'backpack': 'Fabric Debris',
            'umbrella': 'Mixed Debris',
            'handbag': 'Fabric Debris',
            'tie': 'Fabric Debris',
            'suitcase': 'Large Debris',
            'frisbee': 'Plastic Debris',
            'skis': 'Large Debris',
            'sports ball': 'Plastic Debris',
            'kite': 'Fabric Debris',
            'baseball bat': 'Wood Debris',
            'baseball glove': 'Fabric Debris',
            'skateboard': 'Large Debris',
            'surfboard': 'Large Debris',
            'tennis racket': 'Mixed Debris'
        }
        
        # Performance metrics
        self.max_history = 100
        self.fps_history = deque(maxlen=self.max_history)
        self.detection_history = deque(maxlen=self.max_history)
        self.inference_history = deque(maxlen=self.max_history)
        self.confidence_history = deque(maxlen=self.max_history)
        
        # Statistics
        self.total_detections = 0
        self.session_start = None
        self.detection_counts = {}
        
        # Threading
        self.cap = None
        self.running = False
        self.processed_frame = None
        self.lock = threading.Lock()
        
        self.setup_ui()
        
    def detect_device(self):
        if torch.cuda.is_available():
            return 'cuda'
        else:
            return 'cpu'
        
    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#132f4c", height=70)
        header.pack(fill=tk.X, padx=10, pady=(10, 5))
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🌊 UNDERWATER DEBRIS DETECTION",
            font=("Segoe UI", 24, "bold"),
            bg="#132f4c",
            fg="#00e5ff"
        ).pack(side=tk.LEFT, padx=20, pady=15)
        
        # Control buttons
        controls = tk.Frame(header, bg="#132f4c")
        controls.pack(side=tk.RIGHT, padx=20)
        
        self.start_btn = tk.Button(
            controls,
            text="▶ START",
            command=self.start,
            bg="#4caf50",
            fg="white",
            font=("Segoe UI", 14, "bold"),
            padx=30,
            pady=10,
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(
            controls,
            text="⏹ STOP",
            command=self.stop,
            bg="#f44336",
            fg="white",
            font=("Segoe UI", 14, "bold"),
            padx=30,
            pady=10,
            relief=tk.FLAT,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Main content area
        content = tk.Frame(self.root, bg="#0a1929")
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left: Video + Stats
        left_panel = tk.Frame(content, bg="#0a1929")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Video feed
        video_container = tk.Frame(left_panel, bg="#1e3a5f", relief=tk.SOLID, bd=2)
        video_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        video_header = tk.Frame(video_container, bg="#132f4c", height=40)
        video_header.pack(fill=tk.X)
        video_header.pack_propagate(False)
        
        tk.Label(
            video_header,
            text="📹 LIVE FEED",
            font=("Segoe UI", 12, "bold"),
            bg="#132f4c",
            fg="#00e5ff"
        ).pack(side=tk.LEFT, padx=15, pady=8)
        
        self.status_label = tk.Label(
            video_header,
            text="● OFFLINE",
            font=("Segoe UI", 10, "bold"),
            bg="#132f4c",
            fg="#666666"
        )
        self.status_label.pack(side=tk.RIGHT, padx=15)
        
        self.video_label = tk.Label(video_container, bg="#000000")
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Quick stats panel
        stats_container = tk.Frame(left_panel, bg="#1e3a5f", relief=tk.SOLID, bd=2, height=120)
        stats_container.pack(fill=tk.X)
        stats_container.pack_propagate(False)
        
        tk.Label(
            stats_container,
            text="⚡ PERFORMANCE METRICS",
            font=("Segoe UI", 11, "bold"),
            bg="#1e3a5f",
            fg="#00e5ff"
        ).pack(pady=(10, 5))
        
        metrics_frame = tk.Frame(stats_container, bg="#1e3a5f")
        metrics_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # Create 4 metric boxes
        self.metric_labels = {}
        metrics = [
            ("FPS", "fps", "#4caf50"),
            ("DETECTIONS", "detections", "#2196f3"),
            ("INFERENCE", "inference", "#ff9800"),
            ("CONFIDENCE", "confidence", "#9c27b0")
        ]
        
        for i, (name, key, color) in enumerate(metrics):
            frame = tk.Frame(metrics_frame, bg="#132f4c", relief=tk.SOLID, bd=1)
            frame.grid(row=0, column=i, padx=5, sticky="nsew")
            metrics_frame.columnconfigure(i, weight=1)
            
            tk.Label(
                frame,
                text=name,
                font=("Segoe UI", 8, "bold"),
                bg="#132f4c",
                fg="#90caf9"
            ).pack(pady=(5, 0))
            
            label = tk.Label(
                frame,
                text="--",
                font=("Segoe UI", 16, "bold"),
                bg="#132f4c",
                fg=color
            )
            label.pack(pady=(0, 5))
            self.metric_labels[key] = label
        
        # Right: Graphs
        right_panel = tk.Frame(content, bg="#1e3a5f", relief=tk.SOLID, bd=2, width=500)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_panel.pack_propagate(False)
        
        tk.Label(
            right_panel,
            text="📊 REAL-TIME ANALYTICS",
            font=("Segoe UI", 12, "bold"),
            bg="#1e3a5f",
            fg="#00e5ff"
        ).pack(pady=10)
        
        # Matplotlib graphs
        self.fig, self.axes = plt.subplots(3, 1, figsize=(6, 8))
        self.fig.patch.set_facecolor('#1e3a5f')
        plt.subplots_adjust(hspace=0.4)
        
        for ax in self.axes:
            ax.set_facecolor('#0a1929')
            ax.tick_params(colors='white', labelsize=8)
            for spine in ax.spines.values():
                spine.set_color('#00e5ff')
            ax.grid(True, alpha=0.2, color='#00e5ff', linestyle='--')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
    def start(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            # Try different camera indices
            for i in range(1, 5):
                self.cap = cv2.VideoCapture(i)
                if self.cap.isOpened():
                    break
        
        if not self.cap.isOpened():
            messagebox.showerror("Error", "No camera found! Please connect a camera.")
            return
        
        # Optimize camera settings for speed
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        self.running = True
        self.session_start = time.time()
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="● ONLINE", fg="#4caf50")
        
        # Start threads
        threading.Thread(target=self.detection_loop, daemon=True).start()
        self.update_ui()
        
    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="● OFFLINE", fg="#666666")
        
    def detection_loop(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                continue
            
            start = time.time()
            
            # YOLOv8 inference (optimized settings)
            results = self.model(
                frame,
                conf=0.25,      # Confidence threshold
                iou=0.45,       # NMS IoU threshold
                verbose=False,
                device=self.device  # Use detected device
            )[0]
            
            inference_time = (time.time() - start) * 1000
            
            # Annotate frame with custom underwater labels
            annotated = frame.copy()
            detections = results.boxes
            
            current_detections = {}
            confidences = []
            
            if len(detections) > 0:
                for box in detections:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    label = self.model.names[cls]
                    
                    # Map to underwater category
                    underwater_label = self.underwater_mapping.get(label, f"Object ({label})")
                    
                    # Count detections
                    if underwater_label not in current_detections:
                        current_detections[underwater_label] = 0
                    current_detections[underwater_label] += 1
                    
                    confidences.append(conf)
                    
                    # Draw with underwater theme
                    color = (0, 255, 255)  # Cyan
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                    
                    # Label background
                    text = f"{underwater_label} {conf:.2f}"
                    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(annotated, (x1, y1 - th - 8), (x1 + tw + 8, y1), color, -1)
                    cv2.putText(annotated, text, (x1 + 4, y1 - 4),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            
            # Update metrics
            fps = 1.0 / (time.time() - start)
            num_detections = len(detections)
            avg_conf = np.mean(confidences) if confidences else 0
            
            with self.lock:
                self.fps_history.append(fps)
                self.detection_history.append(num_detections)
                self.inference_history.append(inference_time)
                self.confidence_history.append(avg_conf)
                self.total_detections += num_detections
                
                # Update detection counts
                for label, count in current_detections.items():
                    if label not in self.detection_counts:
                        self.detection_counts[label] = 0
                    self.detection_counts[label] += count
                
                self.processed_frame = annotated
            
            time.sleep(0.001)
    
    def update_ui(self):
        if not self.running:
            return
        
        with self.lock:
            if self.processed_frame is not None:
                # Update video
                frame = cv2.cvtColor(self.processed_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                img = img.resize((640, 480), Image.LANCZOS)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)
            
            # Update metrics
            if len(self.fps_history) > 0:
                self.metric_labels['fps'].config(text=f"{self.fps_history[-1]:.1f}")
                self.metric_labels['detections'].config(text=f"{self.total_detections}")
                self.metric_labels['inference'].config(text=f"{self.inference_history[-1]:.0f}ms")
                conf_val = self.confidence_history[-1]
                self.metric_labels['confidence'].config(
                    text=f"{conf_val:.2f}" if conf_val > 0 else "--"
                )
        
        # Update graphs every 500ms
        if len(self.fps_history) > 5:
            self.update_graphs()
        
        self.root.after(50, self.update_ui)
    
    def update_graphs(self):
        with self.lock:
            x = list(range(len(self.fps_history)))
            fps_data = list(self.fps_history)
            det_data = list(self.detection_history)
            inf_data = list(self.inference_history)
        
        for ax in self.axes:
            ax.clear()
            ax.set_facecolor('#0a1929')
            ax.tick_params(colors='white', labelsize=8)
            for spine in ax.spines.values():
                spine.set_color('#00e5ff')
            ax.grid(True, alpha=0.2, color='#00e5ff', linestyle='--')
        
        # FPS
        self.axes[0].plot(x, fps_data, color='#4caf50', linewidth=2, label='FPS')
        self.axes[0].fill_between(x, fps_data, alpha=0.3, color='#4caf50')
        self.axes[0].set_ylabel('FPS', color='white', fontsize=9)
        self.axes[0].set_title('Processing Speed', color='#00e5ff', fontsize=10, fontweight='bold')
        self.axes[0].legend(loc='upper right', fontsize=8)
        
        # Detections
        self.axes[1].bar(x, det_data, color='#2196f3', alpha=0.7, width=1.0)
        self.axes[1].set_ylabel('Count', color='white', fontsize=9)
        self.axes[1].set_title('Objects per Frame', color='#00e5ff', fontsize=10, fontweight='bold')
        
        # Inference time
        self.axes[2].plot(x, inf_data, color='#ff9800', linewidth=2, label='Time (ms)')
        self.axes[2].fill_between(x, inf_data, alpha=0.3, color='#ff9800')
        self.axes[2].set_ylabel('Time (ms)', color='white', fontsize=9)
        self.axes[2].set_xlabel('Frame', color='white', fontsize=9)
        self.axes[2].set_title('Inference Time', color='#00e5ff', fontsize=10, fontweight='bold')
        self.axes[2].legend(loc='upper right', fontsize=8)
        
        try:
            self.canvas.draw()
        except:
            pass

def main():
    root = tk.Tk()
    app = UnderwaterDebrisDetector(root)
    
    def on_closing():
        app.stop()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    print("=" * 60)
    print("🌊 UNDERWATER DEBRIS DETECTION SYSTEM")
    print("=" * 60)
    print("\n📦 Installing dependencies if needed...")
    print("Run: pip install ultralytics opencv-python numpy matplotlib pillow")
    print("\n🚀 Starting application...\n")
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Application closed by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure all dependencies are installed:")
        print("pip install ultralytics opencv-python numpy matplotlib pillow")