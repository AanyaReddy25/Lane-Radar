# Lane Radar

## Smart Queue Analysis and Checkout Time Estimation

Lane Radar is a computer vision project designed to analyze supermarket checkout queues and estimate customer waiting times using object detection and image classification.

The project initially focused on comparing pretrained object detection models for people counting. It has since been extended into an integrated working prototype that detects people and shopping trolleys, classifies trolley fullness, analyzes queue length, and estimates checkout waiting time from a supermarket image.

## Project Objectives

- Detect people in supermarket checkout images.
- Detect shopping trolleys using a custom-trained object detection model.
- Classify shopping trolleys based on their fullness.
- Analyze queue length and categorize queues.
- Estimate checkout waiting time using trolley fullness.
- Evaluate and compare different computer vision models.

## Models Evaluated

The initial model comparison included:

- YOLOv8n
- YOLO11n
- Faster R-CNN ResNet50 FPN

For the working prototype, the following models are used:

- **YOLO11n:** Pretrained model used for person detection.
- **Custom YOLO Model:** Trained to detect shopping trolleys.
- **ResNet18:** Trained to classify trolley fullness into three categories.

## Initial Model Evaluation Results

The initial evaluation compared three pretrained object detection models using a dataset of 20 supermarket checkout images.

| Model | MAE | RMSE | Exact Match (%) | Within ±1 (%) |
|---|---:|---:|---:|---:|
| YOLOv8n | 2.60 | 3.421 | 20.0 | 45.0 |
| YOLO11n | 2.40 | 2.966 | 15.0 | 30.0 |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 | 5.0 | 20.0 |

YOLO11n achieved the lowest MAE and RMSE among the evaluated models.

## Dataset

The project uses separate datasets for people counting evaluation, trolley detection, and trolley fullness classification.

### People Counting Evaluation Dataset

- 20 supermarket checkout images.
- Manually assigned ground-truth people counts.
- Stored in `data/eval_images/` and documented in `data/eval_dataset.csv`.

### Trolley Detection Dataset

A separate trolley dataset was used to train and evaluate the custom YOLO model.

### Trolley Fullness Dataset

A manually labelled dataset of 100 trolley images was prepared for the ResNet18 fullness classifier.

The three classes are:

- Full
- Half-filled
- Light

The dataset was divided into:

| Dataset Split | Number of Images |
|---|---:|
| Training | 70 |
| Validation | 15 |
| Testing | 15 |
| **Total** | **100** |

The dataset labels are available in `data/trolley_fullness/fullness_labels.csv`, and the prepared images are stored in `data/trolley_fullness/prepared_dataset/`.

## Milestone 2 – Integrated Working Prototype

The second milestone focused on connecting the individual models and developing a complete image-based queue analysis pipeline.

### Features Implemented

**1. Person Detection**

YOLO11n detects people in the uploaded supermarket image and provides the person count.

**2. Trolley Detection**

A custom-trained YOLO model identifies shopping trolleys and draws bounding boxes around the detected objects.

**3. Trolley Fullness Classification**

A ResNet18 image classification model predicts the fullness of each detected trolley.

Each trolley is classified into one of three categories:

- Light
- Half-filled
- Full

The model also provides a confidence score for each prediction.

**4. Queue Analysis**

The detected people are used to calculate the queue length.

The queue is categorized as:

- No Queue: 0 people
- Short Queue: 1–3 people
- Medium Queue: 4–6 people
- Long Queue: More than 6 people

**5. Checkout Time Estimation**

The system estimates waiting time based on trolley fullness.

The current assumed checkout times are:

| Trolley Category | Estimated Checkout Time |
|---|---:|
| Light | 1.75 minutes |
| Half-filled | 4.5 minutes |
| Full | 8 minutes |

For people without an associated detected trolley, the system uses the Light category time of 1.75 minutes as a fallback.

The final estimate is calculated by adding the estimated checkout times of the detected trolleys and the fallback time for the remaining people.

These values are assumptions used by the prototype and have not yet been validated against actual checkout timestamps.

**6. Image Annotation and Output**

The system draws bounding boxes around detected people and trolleys. Trolley boxes are labelled with their predicted fullness category and confidence score.

The annotated image is saved in:

`milestone2/results/lane_radar_result.jpg`

The terminal also displays the detection results, queue category, trolley fullness breakdown, and estimated waiting time.

## Model Development and Evaluation

### Custom Trolley Detection Model

The custom YOLO trolley detection model was trained using a separate trolley dataset.

Test evaluation results:

- Precision: 91.20%
- Recall: 82.14%
- mAP50: 91.54%
- mAP50-95: 71.92%
- Inference time: 5.5 ms per image

### Trolley Fullness Classification Model

A ResNet18 model was trained using the manually labelled 100-image trolley dataset.

The V2 model achieved:

- Test Accuracy: 93.33%
- Best Validation Accuracy: 73.33%

The test set contained only 15 images, so these results are preliminary and should not be considered representative of performance across all supermarket environments.

## Technologies Used

- Python
- PyTorch
- Ultralytics YOLO
- YOLO11n
- ResNet18
- OpenCV
- Pandas
- NumPy
- Torchvision
- Google Colab
- Visual Studio Code

## Repository Structure

```text
Lane-Radar/
├── data/
│   ├── eval_dataset.csv
│   ├── eval_images/
│   ├── compressed_images/
│   └── trolley_fullness/
│       ├── fullness_labels.csv
│       └── prepared_dataset/
│           ├── train/
│           ├── val/
│           └── test/
├── milestone2/
│   ├── experiments/
│   ├── models/
│   │   ├── trolley_model.pt
│   │   └── trolley_fullness_model_v2.pth
│   ├── results/
│   │   └── fullness_v2/
│   ├── main.py
│   ├── person_detection.py
│   ├── trolley_detection.py
│   ├── queue_analysis.py
│   └── time_estimation.py
├── results/
├── src/
│   ├── core.py
│   └── evaluate.py
├── lane_radar.ipynb
├── train_fullness.py
├── predict_fullness.py
├── test_fullness_integration.py
├── labeling_app.py
├── requirements.txt
├── README.md
├── REPORT.md
└── LICENSE
```

## Installation

Clone the repository:

```bash
git clone https://github.com/AanyaReddy25/Lane-Radar.git
```

Open the project folder:

```bash
cd Lane-Radar
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

The trained model files must be available in `milestone2/models/` before running the integrated prototype.

## Running the Integrated Prototype

Run the following command from the project root directory:

```bash
python -m milestone2.main
```

When prompted, enter the path to a supermarket checkout image.

The system will:

1. Load the detection and classification models.
2. Detect people in the image.
3. Detect shopping trolleys.
4. Classify trolley fullness.
5. Analyze the queue.
6. Estimate checkout waiting time.
7. Generate and save an annotated output image.

## Training the Trolley Fullness Classifier

To train the ResNet18 trolley fullness classification model, run:

```bash
python train_fullness.py
```

To test predictions using the trained model, run:

```bash
python predict_fullness.py
```

The dataset is organized into training, validation, and testing folders under `data/trolley_fullness/prepared_dataset/`.

## Running the Initial Evaluation

The evaluation script supports three pretrained object detection models.

YOLO11n:

```bash
python src/evaluate.py --model yolo11n
```

YOLOv8n:

```bash
python src/evaluate.py --model yolov8n
```

Faster R-CNN:

```bash
python src/evaluate.py --model fasterrcnn
```

Evaluation results are saved in the `results/` directory.

## Evaluation Metrics

The project uses the following metrics:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Exact Match Accuracy
- Within ±1 Accuracy
- Precision
- Recall
- mAP50
- mAP50-95
- Classification Accuracy
- Average Inference Time

## Current Limitations

- The current prototype works with uploaded images and does not support live video surveillance.
- Person detection currently counts all detected people in the image, including background shoppers and cashiers.
- Multiple checkout lanes in the same image may be combined into one queue.
- Some shopping trolleys may be missed due to occlusion, viewing angle, or image quality.
- Trolley fullness predictions can be affected by perspective and partially hidden items.
- The system does not yet associate each detected person with a specific trolley.
- Checkout times are based on assumed values and have not been validated using real checkout timestamps.
- The fullness classification dataset is relatively small, so further testing is required.

## Future Improvements

- Implement Region of Interest (ROI)-based queue detection to focus on actual checkout waiting areas.
- Improve person-to-trolley association.
- Expand the trolley fullness dataset with more varied images.
- Improve detection in crowded and partially occluded scenes.
- Validate waiting-time estimates using actual checkout data.
- Develop a user-friendly interface for image upload and result visualization.
- Explore video-based analysis as a possible future extension.

## Milestone 2 Status

The current version of Lane Radar provides an integrated image-based prototype combining person detection, custom trolley detection, trolley fullness classification, queue analysis, and checkout time estimation.

The project has progressed from evaluating pretrained object detection models to building a connected system that analyzes supermarket checkout images and generates an estimated waiting time.

Further improvements will focus on more accurate queue identification, better person-to-trolley association, and validation of the estimated checkout times.

## Report

Detailed methodology, model development, evaluation results, implementation details, limitations, and error analysis are available in `REPORT.md`.