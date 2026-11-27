
from ultralytics import YOLO


class TrolleyDetector:

    def __init__(self, model_path="milestone2/models/trolley_model.pt"):
        self.model = YOLO(model_path)

    def detect_trolleys(self, image_path, confidence=0.50):

        results = self.model.predict(
            source=image_path,
            conf=confidence,
            verbose=False
        )

        detected_trolleys = []

        for box in results[0].boxes:

            coordinates = box.xyxy[0].tolist()

            detected_trolleys.append({
                "box": coordinates,
                "fullness": "Not estimated"
            })

        trolley_count = len(detected_trolleys)

        return trolley_count, detected_trolleys
