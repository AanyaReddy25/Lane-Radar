
from ultralytics import YOLO


class PersonDetector:

    def __init__(self, model_path="yolo11n.pt"):
        self.model = YOLO(model_path)

    def detect_people(self, image_path, confidence=0.25):

        results = self.model.predict(
            source=image_path,
            classes=[0],
            conf=confidence,
            verbose=False
        )

        person_count = len(results[0].boxes)

        detected_boxes = []

        for box in results[0].boxes:
            coordinates = box.xyxy[0].tolist()
            detected_boxes.append(coordinates)

        annotated_image = results[0].plot()

        return person_count, detected_boxes, annotated_image
