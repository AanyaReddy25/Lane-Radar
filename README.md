
# Lane Radar
## Smart Queue and Checkout Time Estimation

Lane Radar is a computer vision project that estimates the number of people waiting at supermarket checkout lanes using pretrained object detection models.

The project compares YOLOv8n, YOLO11n, and Faster R-CNN ResNet50 FPN to identify a suitable model for checkout queue estimation.

## Project Objectives

- Detect people in supermarket checkout images.
- Estimate the number of people in checkout queues.
- Evaluate and compare pretrained object detection models.
- Identify a suitable model for future checkout-time estimation.

## Models Evaluated

- YOLOv8n
- YOLO11n
- Faster R-CNN ResNet50 FPN

## Evaluation Results

| Model | MAE | RMSE | Exact Match (%) | Within ±1 (%) |
|---|---:|---:|---:|---:|
| YOLOv8n | 2.60 | 3.421 | 20.0 | 45.0 |
| YOLO11n | 2.40 | 2.966 | 15.0 | 30.0 |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 | 5.0 | 20.0 |

YOLO11n achieved the lowest MAE and RMSE in the evaluation.

## Dataset

The evaluation dataset contains 20 supermarket checkout images with manually assigned ground-truth people counts.

Dataset files:
- `data/eval_dataset.csv`
- `data/eval_images/`
- `data/compressed_images/`

## Technologies Used

- Python
- Google Colab
- PyTorch
- Ultralytics YOLO
- Torchvision
- OpenCV
- Pandas
- NumPy

## Repository Structure

```text

Lane-Radar/
├── data/
│   ├── eval_dataset.csv
│   ├── eval_images/
│   └── compressed_images/
├── results/
│   ├── model_evaluation.csv
│   ├── model_comparison.csv
│   └── YOLO11n_evaluation.csv
├── src/
│   ├── core.py
│   └── evaluate.py
├── lane_radar.ipynb
├── README.md
├── REPORT.md
└── LICENSE

```

## Installation

Install the required libraries:

```bash
pip install ultralytics torch torchvision pandas numpy pillow
```

## Running the Project

1. Open the project notebook in Google Colab.
2. Upload or extract the Lane Radar project files.
3. Install the required dependencies.
4. Run the notebook cells in order.
5. Evaluate the models on the 20-image dataset.
6. View the evaluation metrics and comparison CSV files in the `results/` directory.

## Evaluation Metrics

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Exact Match Accuracy
- Within ±1 Accuracy
- Average Inference Time

## Limitations

The current evaluation uses only 20 images and pretrained models. The system estimates people counts but does not yet predict actual checkout waiting time.

## Future Work

- Expand the evaluation dataset.
- Fine-tune the object detection models.
- Improve counting in crowded scenes.
- Estimate checkout waiting time.
- Develop a real-time checkout lane monitoring interface.

## Report

Detailed methodology, results, model selection, limitations, and error analysis are available in `REPORT.md`.


## Running the Evaluation Script

The evaluation script supports three pretrained models.

### Run YOLO11n (default)

```bash
python src/evaluate.py --model yolo11n
```

### Run YOLOv8n

```bash
python src/evaluate.py --model yolov8n
```

### Run Faster R-CNN

```bash
python src/evaluate.py --model fasterrcnn
```

The script evaluates the model on the evaluation dataset and calculates:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Exact Match Accuracy
- Within ±1 Accuracy
- Average Inference Time

Evaluation results are saved in the `results/` directory.

The model can be changed using the `--model` argument without modifying the source code.


## Milestone 2 – Working Prototype, First Improvement and Alpha Demo

### Project Overview

For Milestone 2, I started turning Lane Radar into a working prototype. The main aim was to build a system that can identify people and shopping trolleys in a supermarket image, analyze the queue, and provide an estimated checkout waiting time.

I focused on connecting the different parts of the project so that they work together as one system instead of testing each model separately.

### Features Implemented

The current prototype includes the following features:

- **Person Detection:** Uses YOLO11n to identify and count people in a supermarket image.
- **Trolley Detection:** Uses a custom-trained YOLO model to detect shopping trolleys.
- **Queue Analysis:** Combines the detection results to calculate the queue length and classify it as a short, medium, or long queue.
- **Waiting Time Estimation:** Estimates the waiting time using an average checkout time of 2.5 minutes per person.
- **Image Annotation:** Draws bounding boxes around detected people and trolleys and saves the resulting image for review.

### Model Development

Along with person detection, I trained a custom YOLO model to identify shopping trolleys. The model was trained using a trolley dataset and evaluated on a separate test set.

The test results were:

- Precision: 91.20%
- Recall: 82.14%
- mAP50: 91.54%
- mAP50-95: 71.92%
- Inference time: 5.5 ms per image

These results show that the custom model can identify shopping trolleys reasonably well on the test dataset.

### How to Run the Prototype

1. Clone the repository:

   `git clone https://github.com/AanyaReddy25/Lane-Radar.git`

2. Open the project folder:

   `cd Lane-Radar`

3. Install the required libraries:

   `pip install -r requirements.txt`

4. Run the prototype:

   `python -m milestone2.main`

5. When prompted, provide the path to a supermarket image for analysis.

The program will detect people and trolleys, analyze the queue, estimate the waiting time, and save an annotated output image inside `milestone2/results/`.

### Current Limitations and Future Improvements

There are still a few parts of the project that need further development.

- Trolley fullness classification (light, half-filled, and full) is not yet integrated into the working prototype.
- Initial experiments with grocery item detection were not successful, so this feature needs further work.
- The waiting time is currently calculated using an assumed average of 2.5 minutes per person. It will need to be tested against actual checkout data to improve its accuracy.
- The current prototype runs through the Python terminal. A user-friendly interface is still planned.

### Milestone 2 Status

The current version provides a working foundation for Lane Radar by connecting person detection, trolley detection, queue analysis, and waiting time estimation. The next stage will focus on improving the accuracy of the predictions, completing the remaining features, and making the system easier for supermarket users to interact with.





