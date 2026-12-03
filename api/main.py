
import base64
import tempfile
from pathlib import Path

import cv2
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.core import predict_people, DEVICE
from milestone2.trolley_detection import TrolleyDetector
from milestone2.queue_analysis import QueueAnalyzer
from milestone2.time_estimation import TimeEstimator


# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

app = FastAPI(title="Lane Radar API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
MAX_FILE_SIZE = 10 * 1024 * 1024

queue_analyzer = QueueAnalyzer()
time_estimator = TimeEstimator()

_trolley_detector = None


def get_trolley_detector():
    global _trolley_detector

    if _trolley_detector is None:
        _trolley_detector = TrolleyDetector()

    return _trolley_detector


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_fullness_counts(trolley_detections):
    counts = {
        "Full": 0,
        "Half-filled": 0,
        "Light": 0
    }

    for trolley in trolley_detections:
        fullness = trolley.get("fullness")

        if fullness in counts:
            counts[fullness] += 1

    return counts


def create_annotated_image(image, person_boxes, trolley_detections):
    annotated = image.copy()

    # Draw people detections in green
    for box in person_boxes:
        x1, y1, x2, y2 = map(int, box)

        cv2.rectangle(
            annotated,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        cv2.putText(
            annotated,
            "Person",
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2
        )

    # Draw trolleys using their fullness category
    colors = {
        "Light": (0, 255, 255),
        "Half-filled": (255, 165, 0),
        "Full": (0, 0, 255)
    }

    for trolley in trolley_detections:
        x1, y1, x2, y2 = map(
            int,
            trolley["box"]
        )

        fullness = trolley.get("fullness", "Unknown")
        color = colors.get(fullness, (255, 255, 255))

        cv2.rectangle(
            annotated,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            annotated,
            f"Trolley: {fullness}",
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )

    success, buffer = cv2.imencode(".jpg", annotated)

    if not success:
        raise RuntimeError("Could not encode annotated image.")

    encoded = base64.b64encode(buffer).decode("utf-8")

    return f"data:image/jpeg;base64,{encoded}"


def build_response(person_count, trolley_detections, annotated_image=None):
    fullness = get_fullness_counts(trolley_detections)

    queue_result = queue_analyzer.analyze_queue(
        person_count,
        trolley_detections
    )

    wait_time = time_estimator.estimate_time(
        person_count,
        trolley_detections
    )

    return {
        "people_count": person_count,
        "trolley_count": len(trolley_detections),
        "full_trolleys": fullness["Full"],
        "half_trolleys": fullness["Half-filled"],
        "light_trolleys": fullness["Light"],
        "estimated_wait_minutes": wait_time,
        "queue_category": queue_result["queue_status"],
        "annotated_image": annotated_image
    }


# --------------------------------------------------
# IMAGE ANALYSIS ENDPOINT
# --------------------------------------------------

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):

    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are accepted."
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must be smaller than 10 MB."
        )

    image_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )

    
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".jpg",
            delete=False
        ) as temp_image:
            temp_image.write(image_bytes)
            temp_image.flush()
            temp_path = temp_image.name

        people_result = predict_people(
            temp_path,
            model_name="yolo11n",
            confidence=0.25,
            device=DEVICE,
            return_details=True
        )

        person_count = people_result["people_count"]
        person_boxes = people_result["person_boxes"]

        trolley_detector = get_trolley_detector()

        trolley_count, trolley_detections = (
            trolley_detector.detect_trolleys(
                temp_path,
                confidence=0.50
            )
        )

        annotated_image = create_annotated_image(
            image,
            person_boxes,
            trolley_detections
        )

        return build_response(
            person_count,
            trolley_detections,
            annotated_image
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image analysis failed: {str(error)}"
        )

    finally:
        if temp_path and Path(temp_path).exists():
            Path(temp_path).unlink()


# --------------------------------------------------
# WAITING TIME RECALCULATION ENDPOINT
# --------------------------------------------------

class RecalculateRequest(BaseModel):
    people_count: int
    trolley_count: int
    full_trolleys: int
    half_trolleys: int
    light_trolleys: int


@app.post("/recalculate")
def recalculate_waiting_time(data: RecalculateRequest):

    values = [
        data.people_count,
        data.trolley_count,
        data.full_trolleys,
        data.half_trolleys,
        data.light_trolleys
    ]

    if any(value < 0 for value in values):
        raise HTTPException(
            status_code=400,
            detail="Counts cannot be negative."
        )

    if data.trolley_count != (
        data.full_trolleys
        + data.half_trolleys
        + data.light_trolleys
    ):
        raise HTTPException(
            status_code=400,
            detail="Trolley count must equal the sum of fullness counts."
        )

    corrected_trolleys = (
        [{"fullness": "Full"}] * data.full_trolleys
        + [{"fullness": "Half-filled"}] * data.half_trolleys
        + [{"fullness": "Light"}] * data.light_trolleys
    )

    return build_response(
        data.people_count,
        corrected_trolleys
    )


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Lane Radar API is running!"
    }