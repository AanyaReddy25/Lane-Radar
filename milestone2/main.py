
import cv2
from pathlib import Path

from .person_detection import PersonDetector
from .trolley_detection import TrolleyDetector
from .queue_analysis import QueueAnalyzer
from .time_estimation import TimeEstimator


# =====================================================
# LANE RADAR - COMPLETE SMART QUEUE ANALYSIS
# =====================================================

def main():

    print("=" * 55)
    print("LANE RADAR - SMART QUEUE ANALYSIS")
    print("=" * 55)

    # 1. GET INPUT IMAGE

    image_path = input(
        "\nEnter the image path: "
    ).strip().strip('"')

    if not Path(image_path).is_file():
        print("Error: Image file not found.")
        return

    image = cv2.imread(image_path)

    if image is None:
        print("Error: Could not read the image.")
        return

    project_dir = Path(__file__).resolve().parent.parent

    # 2. INITIALIZE MODELS

    print("\nLoading Lane Radar models...")

    person_detector = PersonDetector(
        model_path=str(project_dir / "yolo11n.pt")
    )

    trolley_detector = TrolleyDetector(
        trolley_model_path=str(
            project_dir / "milestone2" / "models" / "trolley_model.pt"
        ),
        fullness_model_path=str(
            project_dir / "milestone2" / "models" /
            "trolley_fullness_model_v2.pth"
        )
    )

    queue_analyzer = QueueAnalyzer()
    time_estimator = TimeEstimator()

    print("\nAll models loaded successfully!")

    # 3. DETECT PEOPLE

    print("\nDetecting people...")

    person_count, person_boxes, _ = (
        person_detector.detect_people(image_path)
    )

    print("People detected:", person_count)

    # 4. DETECT TROLLEYS AND CLASSIFY FULLNESS

    print("\nDetecting trolleys and estimating fullness...")

    trolley_count, trolley_detections = (
        trolley_detector.detect_trolleys(
            image_path,
            confidence=0.50
        )
    )

    print("Trolleys detected:", trolley_count)

    # 5. ANALYZE QUEUE

    print("\nAnalyzing checkout queue...")

    analysis = queue_analyzer.analyze_queue(
        person_count,
        trolley_detections
    )

    # 6. ESTIMATE WAITING TIME

    estimated_time = time_estimator.estimate_time(
        person_count,
        trolley_detections
    )

    # 7. DRAW PERSON DETECTIONS

    for box in person_boxes:

        x1, y1, x2, y2 = map(int, box)

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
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

    # 8. DRAW TROLLEY DETECTIONS AND FULLNESS

    fullness_counts = {
        "Light": 0,
        "Half-filled": 0,
        "Full": 0
    }

    print("\n========== TROLLEY DETAILS ==========")

    colors = {
        "Light": (0, 255, 255),
        "Half-filled": (255, 165, 0),
        "Full": (0, 0, 255)
    }

    for index, trolley in enumerate(
        trolley_detections,
        start=1
    ):

        x1, y1, x2, y2 = map(
            int,
            trolley["box"]
        )

        fullness = trolley.get(
            "fullness",
            "Not estimated"
        )

        confidence = trolley.get(
            "fullness_confidence",
            0.0
        )

        if fullness in fullness_counts:
            fullness_counts[fullness] += 1

        color = colors.get(
            fullness,
            (255, 0, 0)
        )

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            color,
            3
        )

        label = (
            f"Trolley {index}: {fullness} "
            f"({confidence:.1f}%)"
        )

        (text_width, text_height), baseline = (
            cv2.getTextSize(
                label,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                2
            )
        )

        label_y = max(y1 - 10, text_height + 10)

        cv2.rectangle(
            image,
            (x1, label_y - text_height - 8),
            (x1 + text_width + 8, label_y + baseline),
            color,
            -1
        )

        cv2.putText(
            image,
            label,
            (x1 + 4, label_y - 4),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 0),
            2
        )

        print(f"\nTrolley {index}")
        print("Fullness:", fullness)
        print("Confidence:", f"{confidence:.2f}%")

        print(
            "Probabilities:",
            trolley.get("fullness_probabilities", {})
        )

    # 9. SAVE ANNOTATED IMAGE

    output_folder = (
        project_dir / "milestone2" / "results"
    )

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_folder / "lane_radar_result.jpg"
    )

    success = cv2.imwrite(
        str(output_path),
        image
    )

    if not success:
        print("\nError: Could not save annotated image.")
        return

    # 10. DISPLAY FINAL RESULTS

    print("\n" + "=" * 55)
    print("LANE RADAR - FINAL RESULTS")
    print("=" * 55)

    print("\nPERSON DETECTION")
    print("People detected:", person_count)

    print("\nTROLLEY DETECTION")
    print("Total trolleys:", trolley_count)

    print("\nTROLLEY FULLNESS SUMMARY")
    print("Light:", fullness_counts["Light"])
    print("Half-filled:", fullness_counts["Half-filled"])
    print("Full:", fullness_counts["Full"])

    print("\nQUEUE ANALYSIS")
    print("Queue length:", analysis["queue_length"])
    print("Queue status:", analysis["queue_status"])

    # WAITING TIME BREAKDOWN

    light_time = fullness_counts["Light"] * 1.75
    half_time = fullness_counts["Half-filled"] * 4.5
    full_time = fullness_counts["Full"] * 8.0

    classified_trolleys = sum(fullness_counts.values())

    remaining_people = max(
        0,
        person_count - classified_trolleys
    )

    remaining_time = remaining_people * 1.75

    print("\nWAITING TIME ESTIMATION")

    print("Light trolley time:", round(light_time, 2), "minutes")
    print("Half-filled trolley time:", round(half_time, 2), "minutes")
    print("Full trolley time:", round(full_time, 2), "minutes")

    print("Additional people:", remaining_people)
    print("Additional people time:", round(remaining_time, 2), "minutes")

    print("\nEstimated waiting time:", estimated_time, "minutes")

    print("\nEstimation assumptions:")
    print("Light trolley: 1.75 minutes")
    print("Half-filled trolley: 4.5 minutes")
    print("Full trolley: 8 minutes")
    print("Additional person: 1.75 minutes")

    print("\nANNOTATED IMAGE")
    print("Saved at:", output_path)

    print("\n" + "=" * 55)
    print("LANE RADAR ANALYSIS COMPLETED!")
    print("=" * 55)


if __name__ == "__main__":
    main()
