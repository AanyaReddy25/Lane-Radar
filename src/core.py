
import os
import torch
from PIL import Image
from ultralytics import YOLO
from torchvision.models.detection import (
    fasterrcnn_resnet50_fpn,
    FasterRCNN_ResNet50_FPN_Weights
)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

SUPPORTED_MODELS = ["yolov8n", "yolo11n", "fasterrcnn"]

_models = {}


def load_model(model_name):
    """Load and cache a selected pretrained object detection model."""

    if model_name not in SUPPORTED_MODELS:
        raise ValueError(
            f"Unsupported model: {model_name}. "
            f"Choose from {SUPPORTED_MODELS}"
        )

    if model_name not in _models:

        if model_name == "yolov8n":
            model = YOLO("yolov8n.pt")
            model.to(DEVICE)
            _models[model_name] = model

        elif model_name == "yolo11n":
            model = YOLO("yolo11n.pt")
            model.to(DEVICE)
            _models[model_name] = model

        elif model_name == "fasterrcnn":
            weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
            model = fasterrcnn_resnet50_fpn(weights=weights)
            model.to(DEVICE)
            model.eval()
            _models[model_name] = model

    return _models[model_name]



def predict_people(image_path, model_name="yolo11n",
                   confidence=0.25, device=DEVICE,
                   return_details=False):
    """
    Predict the number of people in an image.

    By default, returns an integer for compatibility with evaluate.py.
    If return_details=True, returns count, bounding boxes, and annotated image.
    """

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    if not 0 <= confidence <= 1:
        raise ValueError("Confidence must be between 0 and 1.")

    if device not in ["cpu", "cuda"]:
        raise ValueError("Device must be 'cpu' or 'cuda'.")

    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is not available.")

    model = load_model(model_name)

    if model_name in ["yolov8n", "yolo11n"]:

        prediction = model.predict(
            source=image_path,
            classes=[0],
            conf=confidence,
            device=device,
            verbose=False
        )[0]

        person_count = len(prediction.boxes)

        if return_details:
            detected_boxes = prediction.boxes.xyxy.cpu().tolist()
            annotated_image = prediction.plot()

            return {
                "people_count": person_count,
                "person_boxes": detected_boxes,
                "annotated_image": annotated_image
            }

        return person_count

    elif model_name == "fasterrcnn":

        if return_details:
            raise ValueError(
                "Detailed results are currently supported only "
                "for YOLO models."
            )

        image = Image.open(image_path).convert("RGB")

        weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
        image_tensor = weights.transforms()(image).to(device)

        model.to(device)

        with torch.no_grad():
            prediction = model([image_tensor])[0]

        person_count = (
            (prediction["labels"] == 1) &
            (prediction["scores"] >= confidence)
        ).sum().item()

        return int(person_count)
