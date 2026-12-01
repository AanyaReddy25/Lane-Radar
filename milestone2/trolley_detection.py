
import torch
import torch.nn as nn

from pathlib import Path
from PIL import Image
from ultralytics import YOLO
from torchvision import models, transforms


class TrolleyDetector:

    def __init__(
        self,
        trolley_model_path=None,
        fullness_model_path=None
    ):

        # ==========================================
        # 1. DEVICE
        # ==========================================

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        project_dir = Path(__file__).resolve().parent.parent

        # ==========================================
        # 2. LOAD YOLO TROLLEY DETECTION MODEL
        # ==========================================

        if trolley_model_path is None:
            trolley_model_path = (
                project_dir
                / "milestone2"
                / "models"
                / "trolley_model.pt"
            )

        self.trolley_model = YOLO(str(trolley_model_path))

        # ==========================================
        # 3. LOAD FULLNESS CLASSIFICATION MODEL
        # ==========================================

        if fullness_model_path is None:
            fullness_model_path = (
                project_dir
                / "milestone2"
                / "models"
                / "trolley_fullness_model_v2.pth"
            )

        if not Path(fullness_model_path).exists():
            raise FileNotFoundError(
                f"Fullness model not found: {fullness_model_path}"
            )

        checkpoint = torch.load(
            fullness_model_path,
            map_location=self.device,
            weights_only=False
        )

        self.classes = checkpoint["classes"]

        self.fullness_model = models.resnet18(
            weights=None
        )

        input_features = self.fullness_model.fc.in_features

        self.fullness_model.fc = nn.Sequential(
            nn.Dropout(p=0.30),
            nn.Linear(input_features, len(self.classes))
        )

        self.fullness_model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.fullness_model = self.fullness_model.to(
            self.device
        )

        self.fullness_model.eval()

        # ==========================================
        # 4. IMAGE TRANSFORMATION
        # ==========================================

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        print("Trolley detection model loaded.")
        print("Fullness classification model loaded.")
        print("Device:", self.device)
        print("Fullness classes:", self.classes)

    # ==============================================
    # 5. CLASSIFY TROLLEY FULLNESS
    # ==============================================

    def classify_fullness(self, trolley_crop):

        image = Image.fromarray(
            trolley_crop
        ).convert("RGB")

        image_tensor = self.transform(
            image
        ).unsqueeze(0).to(self.device)

        with torch.no_grad():

            outputs = self.fullness_model(
                image_tensor
            )

            probabilities = torch.softmax(
                outputs,
                dim=1
            )[0]

            predicted_index = probabilities.argmax().item()

        predicted_class = self.classes[predicted_index]

        confidence = (
            probabilities[predicted_index].item() * 100
        )

        probability_results = {
            class_name: round(
                probabilities[index].item() * 100, 2
            )
            for index, class_name in enumerate(self.classes)
        }

        return (
            predicted_class,
            round(confidence, 2),
            probability_results
        )

    # ==============================================
    # 6. DETECT TROLLEYS AND ESTIMATE FULLNESS
    # ==============================================

    def detect_trolleys(
        self,
        image_path,
        confidence=0.50
    ):

        image = Image.open(
            image_path
        ).convert("RGB")

        image_array = __import__("numpy").array(image)

        image_height, image_width = image_array.shape[:2]

        results = self.trolley_model.predict(
            source=image_path,
            conf=confidence,
            verbose=False
        )

        detected_trolleys = []

        for box in results[0].boxes:

            coordinates = box.xyxy[0].tolist()

            x1, y1, x2, y2 = map(
                int,
                coordinates
            )

            # Keep coordinates inside the image
            x1 = max(0, min(x1, image_width))
            y1 = max(0, min(y1, image_height))
            x2 = max(0, min(x2, image_width))
            y2 = max(0, min(y2, image_height))

            # Extract trolley image
            trolley_crop = image_array[
                y1:y2,
                x1:x2
            ]

            if trolley_crop.size == 0:

                fullness = "Not estimated"
                fullness_confidence = 0.0
                fullness_probabilities = {}

            else:

                (
                    fullness,
                    fullness_confidence,
                    fullness_probabilities
                ) = self.classify_fullness(
                    trolley_crop
                )

            detected_trolleys.append({

                "box": coordinates,

                "fullness": fullness,

                "fullness_confidence": fullness_confidence,

                "fullness_probabilities": fullness_probabilities

            })

        trolley_count = len(detected_trolleys)

        return trolley_count, detected_trolleys
