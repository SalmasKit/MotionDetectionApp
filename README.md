# Motion Detection System

A real-time motion detection application built with OpenCV and Streamlit that supports both video file processing and live webcam feeds.

## Features

- **Multiple Detection Methods**: 
  - MOG2 (Mixture of Gaussians)
  - KNN (K-Nearest Neighbors) 
  - Frame Differencing
- **Dual Input Modes**: Process video files or live webcam streams
- **Real-time Processing**: Live motion detection with configurable parameters
- **Visual Interface**: Modern, responsive Streamlit UI with real-time statistics
- **Customizable Parameters**: Adjust detection sensitivity, morphological operations, and more

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd MOTION_DETECTION
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

The application will open in your web browser at `http://localhost:8501`

## Requirements

```
streamlit>=1.28.0
opencv-python>=4.8.0
numpy>=1.24.0
```

## Usage

### Video File Processing

1. **Upload a Video**: Click "Choose a video" and select a file (MP4, AVI, MOV, MKV)
2. **Configure Settings**: Adjust parameters in the sidebar
3. **Start Detection**: Click "🚀 Lancer la détection"
4. **Monitor Results**: View real-time processing and statistics

### Webcam Detection

1. **Switch to Webcam Tab**: Click the "🎥 Webcam" tab
2. **Start Camera**: Click "📷 Démarrer la webcam"
3. **Allow Access**: Grant browser permission for camera access
4. **Real-time Detection**: View live motion detection with metrics

## Configuration

### Detection Methods

- **MOG2 (Mixture of Gaussians)**: Adaptive background subtraction
  - History: Number of frames to consider (100-1000)
  - Variance Threshold: Sensitivity threshold (4-100)
  - Shadow Detection: Enable/disable shadow detection

- **KNN (K-Nearest Neighbors)**: K-nearest neighbors background subtraction
  - History: Number of frames to consider (100-1000)
  - Distance Threshold: Distance threshold (100-1000)
  - Shadow Detection: Enable/disable shadow detection

- **Frame Differencing**: Simple frame-to-frame difference comparison

### Post-processing Options

- **Morphological Operations**: Remove noise and fill gaps
  - Kernel Size: Size of morphological kernel (3-15)
- **Binary Threshold**: Threshold for mask binarization (0-255)

### Video Settings

- **Resolution**: Custom width and height (320x180 to 1280x720)

## Output Views

The application provides four simultaneous views:

1. **🎥 Original**: Input video/webcam feed
2. **🎭 Mask**: Binary mask showing motion areas
3. **🔍 Extracted Objects**: Isolated moving objects on black background
4. **✅ Detection**: Original video with bounding boxes and labels

## Statistics

Real-time metrics include:
- **FPS**: Frames per second processing rate
- **Objects**: Number of detected objects in current frame
- **Progress**: Video processing completion percentage
- **Average**: Average objects detected per frame
- **Total Frames**: Total frames processed

## Architecture

### Core Components

- **`app.py`**: Streamlit web application with UI and main logic
- **`video_processor.py`**: Core video processing classes

### Classes

- **`VideoProcessor`**: Base class for motion detection algorithms
- **`FileVideoProcessor`**: Specialized for video file processing
- **`WebcamProcessor`**: Specialized for real-time webcam processing

### Key Methods

- `process_frame()`: Main frame processing pipeline
- `_get_foreground_mask()`: Background subtraction
- `_apply_postprocessing()`: Morphological operations
- `_detect_objects()`: Object detection and bounding box drawing

## Technical Details

### Detection Pipeline

1. **Frame Acquisition**: Capture from video file or webcam
2. **Resizing**: Scale to target resolution
3. **Background Subtraction**: Apply selected algorithm
4. **Post-processing**: Morphological operations and thresholding
5. **Object Detection**: Contour detection and filtering
6. **Visualization**: Draw bounding boxes and labels
7. **Statistics**: Calculate performance metrics

### Performance Considerations

- **Frame Rate Optimization**: Configurable display refresh for webcam
- **Memory Management**: Efficient frame handling and cleanup
- **Resolution Scaling**: Adjustable processing resolution
- **Algorithm Selection**: Choose based on accuracy vs speed requirements

## Troubleshooting

### Common Issues

1. **Webcam Not Detected**:
   - Check camera permissions in browser
   - Ensure no other applications are using the camera
   - Try refreshing the page

2. **Video Processing Slow**:
   - Reduce video resolution in settings
   - Disable morphological operations
   - Use Frame Differencing for faster processing

3. **Poor Detection Quality**:
   - Adjust threshold values
   - Enable morphological operations
   - Try different detection algorithms
   - Ensure good lighting conditions



---

**Motion Detection System** | Built with OpenCV and Streamlit

