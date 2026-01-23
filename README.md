# Visual Cognitive Load and Attention Estimation Using Eye and Facial Behavioral Signals

## 📋 Overview

This project implements a real-time system for estimating cognitive load and attention levels using eye-tracking and facial behavioral signals. It is part of research on **Human-Centric Cybersecurity: Exploring Visual and Behavioral Signals for Security Decision-Making**.

The system analyzes multiple behavioral signals including:
- **Blink Rate** - Frequency of eye blinks (blinks per minute)
- **Gaze Stability** - Consistency of eye gaze position
- **Head Movement** - Stability of head position
- **Pupil Dilation** - Estimated pupil size changes
- **Cognitive Load** - Overall mental workload (Low/Medium/High)
- **Attention Level** - User's attention and focus percentage

## 🎯 Research Context

This project supports research in human-centric cybersecurity by exploring how visual and behavioral signals can inform security decision-making. Understanding cognitive load and attention can help in:
- Detecting user stress during security tasks
- Identifying when users may be more vulnerable to phishing or social engineering
- Optimizing security interface design
- Adaptive security systems that respond to user cognitive state

## ✨ Features

- **Real-time Analysis**: Live webcam feed processing with instant metric calculation
- **Multi-signal Integration**: Combines eye tracking, blink detection, and facial movement analysis
- **Visual Feedback**: On-screen display of all metrics with color-coded cognitive load
- **Data Export**: Automatic session data saving to CSV for further analysis
- **Non-invasive**: Uses standard webcam, no special hardware required

## 🛠️ Requirements

### Dependencies
```
opencv-python>=4.8.0
numpy>=1.24.0
mediapipe>=0.10.0
```

### System Requirements
- Python 3.7 or higher
- Webcam (built-in or external)
- Windows/Linux/macOS

## 📦 Installation

1. **Clone the repository**
```bash
git clone https://github.com/rahulji0805/Visual-Cognitive-Load-and-Attention-Estimation.git
cd Visual-Cognitive-Load-and-Attention-Estimation
```

2. **Create virtual environment (recommended)**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

## 🚀 Usage

### Basic Usage

Run the main script:
```bash
python main.py
```

### Controls
- **Press 'q'**: Quit the application
- **Press 's'**: Save current session data manually

Session data is automatically saved when you exit the application.

### Output

The system displays real-time metrics on the video feed:
- Blink Rate (blinks/minute)
- Gaze Stability (percentage)
- Head Movement (variance score)
- Attention Level (percentage)
- Cognitive Load (Low/Medium/High) with color coding:
  - 🟢 Green = Low
  - 🟡 Orange = Medium
  - 🔴 Red = High

### Data Export

Session data is saved in CSV format with the following fields:
- timestamp
- blink_rate
- gaze_stability
- head_movement
- pupil_dilation
- cognitive_load
- attention_level
- load_score

Files are saved as `session_YYYYMMDD_HHMMSS.csv`

## 📊 Methodology

### Blink Detection
Uses Eye Aspect Ratio (EAR) algorithm to detect blinks. A blink is registered when EAR falls below threshold for consecutive frames.

### Gaze Stability
Tracks pupil center positions over a sliding window and calculates variance to determine gaze stability.

### Head Movement
Monitors nose tip position to detect head movements and calculate stability.

### Cognitive Load Estimation
Integrates multiple signals with weighted combination:
- Blink Rate: 30%
- Gaze Stability: 40%
- Head Movement: 20%
- Pupil Dilation: 10%

Load Score > 70: High cognitive load  
Load Score 40-70: Medium cognitive load  
Load Score < 40: Low cognitive load

## 🔬 Research Applications

This tool can be used for:
- User studies in cybersecurity contexts
- Measuring cognitive load during security tasks
- Analyzing attention patterns in phishing detection
- Evaluating security interface usability
- Collecting training data for machine learning models

## 📁 Project Structure

```
visual-cognitive-load-estimation/
│
├── main.py                 # Main application script
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── data/                  # Directory for session data (auto-created)
│   └── session_*.csv      # Exported session files
└── docs/                  # Additional documentation
    └── methodology.md     # Detailed methodology
    └── project_summary.md   # Detailed project summary
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📝 Citation

If you use this project in your research, please cite:

```bibtex
@software{visual_cognitive_load_estimation,
  title={Visual Cognitive Load and Attention Estimation Using Eye and Facial Behavioral Signals},
  author={RAHUL BHUKAL},
  year={2026},
  url={https://github.com/rahulji0805/Visual-Cognitive-Load-and-Attention-Estimation}
}
```

## 🔗 Related Research

This project is part of broader research on:
- Human-Centric Cybersecurity
- Visual and Behavioral Signals for Security Decision-Making
- Cognitive Load in Security Contexts

## ⚠️ Limitations

- Accuracy depends on lighting conditions
- Requires clear frontal face view
- May not work well with glasses or in low light
- Metrics are estimates, not medical-grade measurements

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

**RAHUL BHUKAL**
- Research Focus: Human-Centric Cybersecurity
- GitHub: [@rahulji0805](https://github.com/rahulji0805)
- Email: bhukalrahul9745@gmail.com

## 🙏 Acknowledgments

- MediaPipe library by Google for facial landmark detection
- OpenCV community for computer vision tools
- Research inspiration from cognitive psychology and HCI fields

---

**Note**: This is a research tool and should not be used for medical diagnosis or high-stakes decision-making without proper validation.