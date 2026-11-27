
import os
import cv2

from .person_detection import PersonDetector
from .trolley_detection import TrolleyDetector
from .queue_analysis import QueueAnalyzer
from .time_estimation import TimeEstimator


def main():

    print("=" * 50)
    print("LANE RADAR - SMART QUEUE ANALYSIS")
    print("=" * 50)

    image_path = input(
        "\nEnter the image path: "
    ).strip().strip('"')

    if not os.path.isfile(image_path):
        print("Error: Image file not found.")
        return

    image = cv2.imread(image_path)

    if image is None:
        print("Error: Could not read the image.")
        return

    person_detector = PersonDetector(
        model_path="yolo11n.pt"
    )

    trolley_detector = TrolleyDetector(
        model_path="milestone2/models/trolley_model.pt"
    )

    queue_analyzer = QueueAnalyzer()
    time_estimator = TimeEstimator()

    print("\nDetecting people...")

    person_count, person_boxes, _ = (
        person_detector.detect_people(image_path)
    )

    print("Detecting trolleys...")

    trolley_count, trolley_detections = (
        trolley_detector.detect_trolleys(image_path)
    )

    analysis = queue_analyzer.analyze_queue(
        person_count,
        trolley_detections
    )

    estimated_time = time_estimator.estimate_time(
        person_count,
        trolley_detections
    )

    # Draw person detections in green
    for box in person_boxes:

        x1, y1, x2, y2 = map(int, box)

        cv2.rectangle(
            image, (x1, y1), (x2, y2),
            (0, 255, 0), 2
        )

        cv2.putText(
            image,
            "Person",
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    # Draw trolley detections in blue
    for trolley in trolley_detections:

        x1, y1, x2, y2 = map(int, trolley["box"])

        cv2.rectangle(
            image, (x1, y1), (x2, y2),
            (255, 0, 0), 2
        )

        cv2.putText(
            image,
            "Trolley",
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 0, 0),
            2
        )

    # Save annotated image
    output_folder = "milestone2/results"
    os.makedirs(output_folder, exist_ok=True)

    output_path = os.path.join(
        output_folder,
        "lane_radar_result.jpg"
    )

    cv2.imwrite(output_path, image)

    # Display final results
    print("\n========== FINAL RESULTS ==========")

    print("People detected:", person_count)
    print("Trolleys detected:", trolley_count)

    print("Queue length:", analysis["queue_length"])
    print("Queue status:", analysis["queue_status"])

    print("\nTrolley Fullness: Not yet estimated")

    print(
        "\nEstimated waiting time:",
        estimated_time,
        "minutes"
    )

    print("Estimation basis: 2.5 minutes per person")

    print("\nAnnotated image saved at:", output_path)

    print("\nLane Radar Analysis Complete!")


if __name__ == "__main__":
    main()
