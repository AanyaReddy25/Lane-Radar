
from ultralytics import YOLO
import cv2
import os

# Load existing pretrained YOLO model
model = YOLO("yolo11n.pt")

crop_folder = "milestone2/results/trolley_crops"

grocery_classes = [
    "bottle", "cup", "bowl",
    "banana", "apple", "sandwich",
    "orange", "broccoli", "carrot",
    "hot dog", "pizza", "donut", "cake"
]

os.makedirs(
    "milestone2/results/grocery_tests",
    exist_ok=True
)

for filename in ["trolley_1.jpg", "trolley_2.jpg"]:

    image_path = os.path.join(crop_folder, filename)
    image = cv2.imread(image_path)

    if image is None:
        print("Could not load:", filename)
        continue

    results = model.predict(
        source=image,
        conf=0.15,
        verbose=False
    )

    detected_items = []

    for box in results[0].boxes:

        class_id = int(box.cls[0])
        class_name = model.names[class_id]

        if class_name in grocery_classes:
            detected_items.append(class_name)

    print("\n", filename)
    print("Detected grocery objects:", detected_items)
    print("Total detected objects:", len(detected_items))

    annotated = results[0].plot()

    output_path = os.path.join(
        "milestone2/results/grocery_tests",
        filename
    )

    cv2.imwrite(output_path, annotated)

print("\nGrocery detection experiment complete!")
