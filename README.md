# Lane Radar
## Smart Queue and Checkout Time Estimation

Lane Radar is a computer vision-based application that analyzes supermarket checkout images to estimate queue length and approximate checkout waiting time. It combines person detection, trolley detection, trolley fullness classification, and a user correction feature through a web dashboard.

## Features

- Detects people using YOLO11n.
- Detects shopping trolleys using a custom-trained YOLO model.
- Classifies trolley fullness using ResNet18 into Light, Half-filled, and Full.
- Analyzes queue length and category.
- Estimates checkout waiting time using trolley fullness assumptions.
- Displays annotated images and analysis results through a React dashboard.
- Allows users to correct detected counts and recalculate waiting time.
- Validates uploaded images and handles invalid input.

## Technologies Used

**Frontend:** React, Vite, JavaScript, CSS

**Backend:** Python, FastAPI, Uvicorn

**Computer Vision and Machine Learning:** YOLO11n, Ultralytics YOLO, ResNet18, PyTorch, OpenCV

**Evaluation and Data Processing:** Pandas, NumPy, scikit-learn

## System Architecture

The React frontend accepts an image and sends it to the FastAPI backend. The backend validates the image and runs the person detection, trolley detection, and fullness classification components. Their outputs are passed to the queue analysis and waiting-time estimation modules. The results and annotated image are returned to the dashboard.

Users can manually correct the detected counts, after which the backend recalculates the waiting-time estimate.

## Repository Structure

```text
Lane-Radar/
├── api/
│   └── main.py
├── frontend/
│   └── lane-radar/
│       ├── src/
│       │   ├── components/
│       │   ├── services/
│       │   ├── App.jsx
│       │   └── styles.css
│       ├── package.json
│       └── README.md
├── milestone2/
│   ├── models/
│   ├── person_detection.py
│   ├── trolley_detection.py
│   ├── queue_analysis.py
│   └── time_estimation.py
├── src/
│   ├── core.py
│   └── evaluate.py
├── data/
├── results/
├── ai-evidence/
├── requirements.txt
├── README.md
└── REPORT.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AanyaReddy25/Lane-Radar.git
cd Lane-Radar
```

### 2. Set up the Python backend

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend/lane-radar
npm install
```

If the frontend requires environment configuration, copy `.env.example` to `.env` and configure the appropriate backend URL.

## Running the Application

### Start the backend

From the repository root:

```bash
python -m uvicorn api.main:app --reload
```

Backend:
`http://127.0.0.1:8000`

API documentation:
`http://127.0.0.1:8000/docs`

### Start the frontend

In a separate terminal:

```bash
cd frontend/lane-radar
npm run dev
```

Frontend:
`http://localhost:5173`

Keep both terminals running while using the application.

## Model Evaluation

The person detection models were evaluated using a 20-image supermarket checkout dataset.

| Model | MAE | RMSE | Exact Match | Within ±1 |
|---|---:|---:|---:|---:|
| YOLOv8n | 2.60 | 3.421 | 20% | 45% |
| YOLO11n | 2.40 | 2.966 | 15% | 30% |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 | 5% | 20% |

YOLO11n was selected for the prototype based on its lower MAE and RMSE and its inference speed.

The latest evaluation run for YOLO11n at confidence 0.25 recorded an MAE of 2.40, RMSE of 3.017, exact match of 15%, within ±1 accuracy of 40%, and average inference time of 0.1929 seconds.

The difference between evaluation runs should be considered when interpreting performance.

## Running the Evaluation

From the repository root:

```bash
python .\src\evaluate.py --model yolo11n --confidence 0.25 --device cpu
```

The evaluation script uses the same core person-detection function as the application and saves the results in the `results/` directory.

## Limitations

- The person-count evaluation dataset is relatively small.
- Background shoppers and checkout staff may be counted.
- Multiple checkout lanes are not yet independently separated.
- People are not individually associated with specific trolleys.
- The application currently analyzes uploaded images rather than continuous live camera footage.

## Project Documentation

Refer to `REPORT.md` for the problem motivation, approach, alternatives, architecture, evaluation results, limitations, and reflection.