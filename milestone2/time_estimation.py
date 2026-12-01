
class TimeEstimator:

    def __init__(
        self,
        light_time=1.75,
        half_filled_time=4.5,
        full_time=8.0
    ):
        self.checkout_times = {
            "Light": light_time,
            "Half-filled": half_filled_time,
            "Full": full_time
        }

    def estimate_time(self, person_count, trolley_detections=None):

        estimated_time = 0
        detected_trolley_count = 0

        # Calculate checkout time for detected trolleys
        if trolley_detections:

            for trolley in trolley_detections:

                fullness = trolley.get("fullness", "Not estimated")

                if fullness in self.checkout_times:

                    estimated_time += self.checkout_times[fullness]
                    detected_trolley_count += 1

        # Customers without an associated detected trolley
        # receive the fallback Light checkout estimate.
        remaining_people = max(
            0,
            person_count - detected_trolley_count
        )

        estimated_time += remaining_people * self.checkout_times["Light"]

        return round(estimated_time, 2)

    def display_estimation(self, person_count, trolley_detections=None):

        estimated_time = self.estimate_time(
            person_count,
            trolley_detections
        )

        fullness_counts = {
            "Light": 0,
            "Half-filled": 0,
            "Full": 0,
            "Not estimated": 0
        }

        if trolley_detections:

            for trolley in trolley_detections:

                fullness = trolley.get("fullness", "Not estimated")

                if fullness in fullness_counts:
                    fullness_counts[fullness] += 1
                else:
                    fullness_counts["Not estimated"] += 1

        print("\n========== CHECKOUT TIME ESTIMATION ==========")

        print("People in Queue:", person_count)

        print("\nTrolley Fullness:")
        print("Light:", fullness_counts["Light"])
        print("Half-filled:", fullness_counts["Half-filled"])
        print("Full:", fullness_counts["Full"])
        print("Not estimated:", fullness_counts["Not estimated"])

        print("\nCheckout Time Assumptions:")
        print("Light trolley: 1.75 minutes")
        print("Half-filled trolley: 4.5 minutes")
        print("Full trolley: 8 minutes")

        print("\nEstimated Waiting Time:", estimated_time, "minutes")

        print("================================================")

        return estimated_time
