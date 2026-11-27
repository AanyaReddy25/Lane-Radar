from milestone2.queue_analysis import QueueAnalyzer
from milestone2.time_estimation import TimeEstimator


def run_experiment():

    queue_analyzer = QueueAnalyzer()

    time_estimator = TimeEstimator()

    test_cases = [
        {"people": 1, "trolleys": 1},
        {"people": 3, "trolleys": 2},
        {"people": 5, "trolleys": 4},
        {"people": 8, "trolleys": 6},
        {"people": 12, "trolleys": 10}
    ]

    print("=" * 50)

    print("LANE RADAR EXPERIMENT")

    print("=" * 50)

    for test in test_cases:

        people = test["people"]

        trolleys = test["trolleys"]

        analysis = queue_analyzer.analyze_queue(
            people,
            trolleys
        )

        estimated_time = time_estimator.estimate_time(
            people
        )

        print("\nTest Case")

        print("People:", people)

        print("Trolleys:", trolleys)

        print(
            "Queue Status:",
            analysis["queue_status"]
        )

        print(
            "Estimated Waiting Time:",
            estimated_time,
            "minutes"
        )


if __name__ == "__main__":

    run_experiment()