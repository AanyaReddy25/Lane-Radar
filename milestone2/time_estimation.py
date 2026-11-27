
class TimeEstimator:

    def __init__(self, average_checkout_time=2.5):
        self.average_checkout_time = average_checkout_time

    def estimate_time(self, person_count, trolley_detections=None):

        estimated_time = (
            person_count * self.average_checkout_time
        )

        return round(estimated_time, 2)

    def display_estimation(self, person_count, trolley_detections=None):

        estimated_time = self.estimate_time(
            person_count,
            trolley_detections
        )

        print("\n--- Checkout Time Estimation ---")
        print("People in Queue:", person_count)
        print("Estimated Waiting Time:", estimated_time, "minutes")
        print("Estimation Basis: 2.5 minutes per person")
        print("Note: Trolley fullness is not included yet.")

        return estimated_time
