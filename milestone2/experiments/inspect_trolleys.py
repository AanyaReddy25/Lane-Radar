
import os
import cv2
from ultralytics import YOLO

# Load the existing trained trolley model
model = YOLO("milestone2/models/trolley_model.pt")

image_path = r"C:\Users\Aanya Reddy\Downloads\Busy Supermarket Checkout Queue.png"

image = cv2.imread(image_path)

if image is None:
    raise ValueError("Could not load the supermarket image.")

# Detect shopping containers
results = model.predict(
    source=image,
    conf=0.50,
    verbose=False
)

output_folder = "milestone2/results/trolley_crops"
os.makedirs(output_folder, exist_ok=True)

print("\n--- TROLLEY INSPECTION ---")

count = 0

for box in results[0].boxes:

    count += 1

    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

    confidence = float(box.conf[0])

    # Crop the detected container
    crop = image[y1:y2, x1:x2]

    if crop.size == 0:
        continue

    crop_path = os.path.join(
        output_folder,
        f"trolley_{count}.jpg"
    )

    cv2.imwrite(crop_path, crop)

    print(f"Detection {count}")
    print(f"Coordinates: {x1}, {y1}, {x2}, {y2}")
    print(f"Confidence: {confidence:.2f}")
    print(f"Saved: {crop_path}")
    print("-" * 30)

print("\nTotal detections:", count)
print("Trolley inspection complete!")
