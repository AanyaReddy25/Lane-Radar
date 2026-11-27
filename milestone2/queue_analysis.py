
class QueueAnalyzer:

    def analyze_queue(self, person_count, trolley_detections):

        trolley_count = len(trolley_detections)

        if person_count == 0:
            queue_status = "No Queue"

        elif person_count <= 3:
            queue_status = "Short Queue"

        elif person_count <= 6:
            queue_status = "Medium Queue"

        else:
            queue_status = "Long Queue"

        return {
            "person_count": person_count,
            "trolley_count": trolley_count,
            "queue_length": person_count,
            "queue_status": queue_status,
            "fullness_estimated": False
        }

    def display_queue_analysis(self, analysis):

        print("\n--- Queue Analysis ---")

        print("People Detected:", analysis["person_count"])
        print("Trolleys Detected:", analysis["trolley_count"])
        print("Queue Length:", analysis["queue_length"])
        print("Queue Status:", analysis["queue_status"])
        print("Trolley Fullness: Not yet estimated")
