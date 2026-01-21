# Methodology: Visual Cognitive Load and Attention Estimation

## Overview

This system estimates real-time cognitive load and attention levels using webcam-based analysis of eye movements and facial behaviors. It employs computer vision techniques to extract behavioral signals that correlate with mental workload.

**Research Question**: How can visual and behavioral signals estimate cognitive load in security decision-making contexts?

---

## Theoretical Foundation

### Cognitive Load Theory
Based on Sweller (1988), cognitive load reflects mental effort. When cognitive demands exceed working memory capacity, performance degrades. We measure this through observable behaviors.

### Behavioral Indicators

1. **Blink Rate**: Normal 15-20/min; High load >25/min; Deep focus <10/min (Recarte & Nunes, 2003)
2. **Pupil Dilation**: Increases with cognitive effort (Kahneman & Beatty, 1966)
3. **Gaze Stability**: Stable fixations = focus; Wandering = distraction (Just & Carpenter, 1976)
4. **Head Movement**: Excessive movement indicates restlessness or discomfort

---

## System Architecture

### Pipeline
```
Webcam → Face Detection → Feature Extraction → Metric Computation → Cognitive Load Estimation
```

### Technology Stack
- **OpenCV**: Video capture and processing
- **MediaPipe**: Facial landmark detection (468 3D landmarks)
- **NumPy**: Statistical computations

---

## Data Collection

### Hardware Requirements
- Webcam: 720p minimum, 30 FPS
- Lighting: 300-500 lux ambient
- Distance: 50-70 cm from camera
- Position: Face centered, frontal view

### Sampling Parameters
- Video: 30 FPS
- Metrics: Updated every second
- Minimum session: 60 seconds (for reliable blink rate)

---

## Feature Extraction

### Facial Landmarks
MediaPipe detects 468 facial landmarks including:
- Eye contours (6 points per eye)
- Iris centers (approximate pupil position)
- Nose tip (head movement reference)

### Key Landmarks
- **Left Eye**: [33, 160, 158, 133, 153, 144]
- **Iris Center**: 468 (left), 473 (right)
- **Nose Tip**: Index 1

---

## Metric Computation

### 1. Blink Detection (Eye Aspect Ratio)

**Formula:**
```
EAR = (||p2-p6|| + ||p3-p5||) / (2 × ||p1-p4||)
```

**Algorithm:**
1. Calculate EAR for both eyes
2. If EAR < 0.21 for 2+ consecutive frames → blink detected
3. Count blinks in 60-second window
4. Blink rate = (count / 60) × 60

**Reference**: Soukupová & Čech (2016)

### 2. Gaze Stability

**Method**: Position variance analysis

1. Track pupil center over 30 frames (1 second)
2. Calculate variance: `var = Σ(x - mean)² / n`
3. Stability score: `100 - variance`

**Interpretation:**
- High (>80%): Focused
- Medium (50-80%): Normal
- Low (<50%): Distracted

### 3. Head Movement

Track nose tip position variance over 30 frames:
- Low (<30): Stable
- Medium (30-70): Normal adjustments
- High (>70): Restless

### 4. Pupil Dilation (Proxy)

Uses eye openness ratio as approximation:
```
openness = vertical_distance / horizontal_distance
```
Scaled to 0-100 range.

**Note**: Not true pupillometry; affected by lighting and individual differences.

---

## Cognitive Load Estimation

### Weighted Fusion Formula
```
Load_Score = 0.3 × (Blink_Rate/40 × 100)
           + 0.4 × (100 - Gaze_Stability)
           + 0.2 × Head_Movement
           + 0.1 × Pupil_Dilation
```

### Weight Rationale
- **Gaze stability (40%)**: Most reliable attention indicator
- **Blink rate (30%)**: Well-established stress marker
- **Head movement (20%)**: Supplementary engagement signal
- **Pupil dilation (10%)**: Proxy measure, less reliable

### Classification
```
Load_Score > 70  → High Cognitive Load
Load_Score 40-70 → Medium Cognitive Load
Load_Score < 40  → Low Cognitive Load
```

### Attention Level
```
Attention_Level = Gaze_Stability
```

---

## Validation Approach

### Internal Validation
- **Temporal smoothing**: Gradual metric changes
- **Cross-validation**: Related metrics should correlate
- **Outlier detection**: Remove impossible values

### External Validation
- **NASA-TLX surveys**: Subjective workload ratings
- **Task performance**: Error rates, completion time
- **Known load tasks**: Easy vs. medium vs. hard
- **Expert observation**: Manual attention coding

### Expected Correlations
- High load → Poor performance
- Low attention → Missed warnings
- High blink rate → High NASA-TLX scores

---

## Experimental Design

### Within-Subject Protocol
1. Baseline (2 min rest)
2. Low-load task
3. Medium-load task
4. High-load task
5. Compare metrics across conditions

### Sample Sizes
- Pilot: 10-15 participants
- Full study: 30-50 (within-subject) or 60-100 (between-subject)

---

## Data Processing

### Preprocessing
1. Quality check: Face detection >90% frames
2. Missing data: Linear interpolation (<1 sec gaps)
3. Smoothing: Moving average (3-5 frames)

### Normalization
Z-score per participant to account for individual baselines:
```
z = (x - μ) / σ
```

### Analysis
- Time series trends
- Change point detection
- Correlation with task events
- Statistical aggregation (mean, median, percentiles)

---

## Limitations

### Technical
- **Lighting dependent**: Poor lighting affects detection
- **Head pose**: Works best frontal view (±30°)
- **Occlusions**: Glasses may interfere
- **Individual differences**: Baseline metrics vary

### Methodological
- **Proxy measures**: Pupil dilation approximated
- **Context dependent**: Screen content affects gaze
- **Temporal resolution**: 60-sec minimum for blink rate
- **Validation needed**: Weights are theoretically motivated

### Ethical
- **Privacy**: Video contains identifiable data (local processing only)
- **Surveillance risk**: Research-only, informed consent required
- **Not clinical-grade**: Estimates only, not medical measurements

---

## Future Improvements

1. **Deep learning**: CNN-based pupil detection and end-to-end estimation
2. **Multi-modal**: Add voice stress, keyboard/mouse dynamics
3. **Personalization**: Individual calibration and adaptive thresholds
4. **Validation studies**: Large-scale data collection with ground truth

---

## Key References

1. Sweller, J. (1988). Cognitive load theory. *Cognitive Science*, 12(2), 257-285.
2. Kahneman, D., & Beatty, J. (1966). Pupil diameter and load on memory. *Science*, 154(3756), 1583-1585.
3. Soukupová, T., & Čech, J. (2016). Real-time eye blink detection. *Computer Vision Winter Workshop*.
4. Recarte, M. A., & Nunes, L. M. (2003). Mental workload while driving. *J. Experimental Psychology*, 9(2), 119.

---

## Configuration Parameters
```python
# Blink Detection
EAR_THRESHOLD = 0.21
BLINK_CONSEC_FRAMES = 2

# Windows
GAZE_WINDOW = 30 frames
HEAD_WINDOW = 30 frames
BLINK_WINDOW = 60 seconds

# Weights
W_BLINK = 0.3
W_GAZE = 0.4
W_HEAD = 0.2
W_PUPIL = 0.1

# Thresholds
HIGH_LOAD = 70
MEDIUM_LOAD = 40
```

---

**Document Version**: 1.0  
**Last Updated**: January 2026