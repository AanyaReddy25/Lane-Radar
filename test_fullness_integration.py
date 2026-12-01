
from milestone2.trolley_detection import TrolleyDetector

print("Testing Lane Radar model integration...")

detector = TrolleyDetector()

print("\nBoth models loaded successfully!")

print("\nTesting trolley detection and fullness classification...")

image_path = input("Enter the path to a supermarket image: ").strip().strip('"')

count, trolleys = detector.detect_trolleys(image_path)

print("\nTrolleys detected:", count)

for index, trolley in enumerate(trolleys, start=1):

    print(f"\nTrolley {index}")
    print("Bounding box:", trolley["box"])
    print("Fullness:", trolley["fullness"])
    print("Confidence:", trolley["fullness_confidence"], "%")
    print("Probabilities:", trolley["fullness_probabilities"])

print("\nIntegration test completed.")