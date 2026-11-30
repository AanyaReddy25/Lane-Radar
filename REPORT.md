# Lane Radar
## Smart Queue and Checkout Time Estimation

## 1. Project Overview

Lane Radar is a computer vision project designed to analyze supermarket checkout queues and estimate how long customers may need to wait before reaching the checkout counter.

The main idea is to help customers identify less crowded checkout lanes by detecting people and shopping trolleys and using this information to estimate queue length and waiting time.

During Milestone 1, I focused on evaluating pretrained object detection models to identify people in supermarket checkout images. For Milestone 2, I moved towards building a working prototype by connecting person detection, trolley detection, queue analysis, and waiting time estimation.

The current prototype takes a supermarket image as input and produces an analysis of the detected people, trolleys, queue status, and estimated waiting time.

## 2. Approach

### 2.1 Overall Approach

I divided the development of Lane Radar into smaller parts so that each component could be developed and tested separately before connecting everything into one system.

The main components are:

1. Person Detection
2. Trolley Detection
3. Queue Analysis
4. Waiting Time Estimation
5. Result Visualization

The system uses computer vision models to identify people and shopping trolleys in an image. The detection results are then passed to the queue analysis and time estimation modules.

### 2.2 Person Detection

For person detection, I evaluated three pretrained object detection models:

- YOLOv8n
- YOLO11n
- Faster R-CNN ResNet50 FPN

All three models were tested using the same 20 supermarket checkout images with manually assigned ground-truth people counts.

YOLO11n was selected for the current prototype because it achieved the lowest MAE and RMSE among the three models, along with the fastest average inference time.

The selected model is used to detect and count people in the input image.

### 2.3 Trolley Detection

I also developed a custom YOLO model to detect shopping trolleys.

The model was trained using a trolley dataset containing 2,793 images and 3,571 trolley bounding boxes. The dataset was divided into training, validation, and testing sets.

The model was evaluated on 280 test images containing 364 trolley instances.

The test results were:

| Metric | Result |
|---|---:|
| Precision | 91.20% |
| Recall | 82.14% |
| mAP50 | 91.54% |
| mAP50-95 | 71.92% |
| Inference time | 5.5 ms per image |

These results show that the custom model can detect shopping trolleys in the test images. The trained model is saved in `milestone2/models/trolley_model.pt` and is used by the current prototype.

### 2.4 Queue Analysis

After detecting people and trolleys, the system passes the detection results to the queue analysis module.

The current implementation uses the number of detected people to determine the queue length and classify the queue.

The queue categories are:

- No Queue: 0 people
- Short Queue: 1–3 people
- Medium Queue: 4–6 people
- Long Queue: More than 6 people

The number of detected trolleys is also included in the analysis. Trolley fullness is not yet used in the queue calculation.

### 2.5 Waiting Time Estimation

The current prototype estimates waiting time using an assumed average checkout time of 2.5 minutes per person.

The calculation is:

Estimated Waiting Time = Number of People × 2.5 minutes

For example, if the system detects 7 people, the estimated waiting time is:

7 × 2.5 = 17.5 minutes

This is a basic estimation method used for the current prototype. The average checkout time has not yet been validated using real supermarket checkout data.

### 2.6 Development and Testing

The prototype was developed using Python and the YOLO object detection framework.

The different components are organized into separate Python files inside the `milestone2` folder. This makes the project easier to understand, test, and improve.

The main prototype is executed through `main.py`, which connects the detection, queue analysis, and time estimation modules.

## 3. System Architecture

### 3.1 Architecture Overview

Lane Radar follows a modular architecture in which each component performs a specific task.

The system starts with a supermarket image as input. The image is passed to the person detection and trolley detection models. Their outputs are then used by the queue analysis and waiting time estimation modules.

Finally, the system displays the results and saves an annotated image.

### 3.2 System Workflow

The current workflow is:

1. The user provides a supermarket checkout image.
2. The system checks whether the image path is valid and reads the image.
3. YOLO11n detects and counts the people in the image.
4. The custom-trained YOLO model detects shopping trolleys.
5. The queue analysis module combines the detection results and determines the queue length and status.
6. The waiting time estimation module calculates the estimated waiting time.
7. The system draws bounding boxes around detected people and trolleys.
8. The final analysis is displayed, and the annotated image is saved.

### 3.3 Architecture Diagram

```text
             Supermarket Image
                     |
                     v
              Image Input
                     |
                     v
              Image Validation
                     |
             +-------+-------+
             |               |
             v               v
       Person Detection   Trolley Detection
          YOLO11n          Custom YOLO Model
             |               |
             v               v
       People Count      Trolley Count
             |               |
             +-------+-------+
                     |
                     v
               Queue Analysis
                     |
                     v
              Queue Status
                     |
                     v
           Waiting Time Estimation
                     |
                     v
              Final Results
                     |
             +-------+-------+
             |               |
             v               v
        Result Display   Annotated Image
                         (Saved Output)
```

### 3.4 Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Person Detection | YOLO11n |
| Trolley Detection | Custom-trained YOLO model |
| Image Processing | OpenCV |
| Model Framework | Ultralytics YOLO |
| Data Handling | Python |
| Development Environment | VS Code and Google Colab |

### 3.5 Error Handling and Limitations

The prototype includes basic input validation to check whether the provided image path exists and whether the image can be read before processing.

There are also some limitations in the current architecture:

- Trolley fullness classification is not yet connected to the main system.
- Grocery item detection is not currently part of the working pipeline.
- Waiting time is based on an assumed average checkout time rather than actual checkout measurements.
- The current prototype runs through the Python terminal and does not yet have a graphical user interface.

These areas can be improved in the next development stage.

## 4. Evaluation Methodology and Results

### 4.1 Person Detection Evaluation Dataset

The person detection evaluation dataset contains 20 images of supermarket checkout lanes and queue scenes.

Each image has a manually assigned ground-truth count of people. The dataset includes different queue sizes, partially visible people, overlapping people, and crowded scenes.

The dataset is stored in:

- `data/eval_images/`
- `data/eval_dataset.csv`

The CSV file contains the image paths and actual people counts.

### 4.2 Evaluation Metrics

The following metrics were used to evaluate the person detection models:

**Mean Absolute Error (MAE)**

MAE measures the average absolute difference between the predicted and actual people counts. A lower MAE indicates more accurate counting.

**Root Mean Squared Error (RMSE)**

RMSE gives more importance to larger counting errors. It helps identify models that occasionally make substantial mistakes.

**Exact Match Accuracy**

This measures the percentage of images where the predicted people count exactly matches the actual count.

**Within ±1 Accuracy**

This measures the percentage of images where the predicted count differs from the actual count by no more than one person.

**Average Inference Time**

This measures the average time taken by a model to process one image.

### 4.3 Person Detection Model Comparison

All three models were evaluated using the same 20 images.

| Model | MAE | RMSE | Exact Match (%) | Within ±1 (%) | Inference Time (s) |
|---|---:|---:|---:|---:|---:|
| YOLOv8n | 2.60 | 3.421 | 20.0 | 45.0 | 0.3191 |
| YOLO11n | 2.40 | 2.966 | 15.0 | 30.0 | 0.1209 |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 | 5.0 | 20.0 | 0.1664 |

### 4.4 Model Selection

YOLO11n was selected for the current prototype.

It achieved the lowest MAE of 2.40 and the lowest RMSE of 2.966. It also had the fastest average inference time of 0.1209 seconds per image.

YOLOv8n performed better in exact match accuracy and within ±1 accuracy. However, YOLO11n had lower average counting error and faster processing speed.

Based on these results, YOLO11n was selected as a suitable starting point for the person detection component.

The results are preliminary because the evaluation dataset contains only 20 images.

### 4.5 Trolley Detection Evaluation

The custom trolley detection model was tested on a separate test set containing 280 images and 364 trolley instances.

| Metric | Result |
|---|---:|
| Test Images | 280 |
| Trolley Instances | 364 |
| Precision | 91.20% |
| Recall | 82.14% |
| mAP50 | 91.54% |
| mAP50-95 | 71.92% |
| Inference Time | 5.5 ms per image |

The model achieved a precision of 91.20% and mAP50 of 91.54%. This indicates that it performed well at identifying trolleys in the test dataset.

However, the recall of 82.14% shows that some trolley instances were still missed.

### 4.6 Working Prototype Output

The current prototype connects the person detection, trolley detection, queue analysis, and waiting time estimation modules.

During testing, the system successfully processed a supermarket image and produced the following example output:

```text
========== FINAL RESULTS ==========

People detected: 7
Trolleys detected: 2
Queue length: 7
Queue status: Long Queue

Trolley Fullness: Not yet estimated

Estimated waiting time: 17.5 minutes
Estimation basis: 2.5 minutes per person

Lane Radar Analysis Complete!
```

The system also generates an annotated image with bounding boxes around detected people and shopping trolleys.

The output image is saved in:

`milestone2/results/lane_radar_result.jpg`

This demonstrates that the main components are connected and working together in the current prototype.

### 4.7 Confidence Threshold Experiment

During Milestone 2, I investigated how changing the confidence threshold affects YOLO11n's people-counting performance.

The original threshold was 0.25. I tested two additional values, 0.35 and 0.50, using the same 20-image evaluation dataset, the same model, and the CPU device.

The results are shown below:

| Metric | Confidence 0.25 | Confidence 0.35 | Confidence 0.50 |
|---|---:|---:|---:|
| MAE | 2.40 | 2.55 | 3.65 |
| RMSE | 3.017 | 3.640 | 5.277 |
| Exact Match | 15% | 20% | 25% |
| Within ±1 | 40% | 55% | 35% |
| Average Inference Time | 0.2792 s | 0.2236 s | 0.2277 s |

The results show that increasing the confidence threshold does not necessarily improve overall counting accuracy.

At 0.50, the model achieved the highest exact-match accuracy of 25%, but its MAE increased to 3.65. This happened because some actual people were missed when their detection confidence was below the selected threshold.

At 0.35, the model achieved the highest Within ±1 accuracy of 55%, compared with 40% at 0.25. Its MAE was slightly higher at 2.55.

Based on the original evaluation priorities, I decided to retain 0.25 as the primary confidence threshold because it produced the lowest MAE and RMSE. However, 0.35 showed a useful improvement in the percentage of images counted within one person of the actual count.

This experiment helped me understand the trade-off between reducing false detections and accidentally missing actual people. It also showed why multiple evaluation metrics are important when selecting model parameters.

The inference times are recorded as individual experiment averages and may vary depending on the system and execution conditions.

### 4.8 Additional Experiments

An initial experiment was also conducted to explore grocery item detection using a pretrained YOLO11n model.

However, the model did not successfully detect grocery objects in the tested trolley images. This experiment showed that a general pretrained model may not be sufficient for identifying grocery items in this particular setting.

Grocery item detection and trolley fullness classification remain areas for further development.

### 4.9 Evaluation Limitations

The current evaluation has some limitations:

- The person detection evaluation dataset contains only 20 images.
- The person detection models were evaluated on supermarket images that may not represent every real checkout environment.
- The trolley detection model was evaluated on a separate dataset, so its metrics should not be directly compared with the person counting metrics.
- The waiting time estimation uses an assumed average of 2.5 minutes per person.
- The confidence threshold experiment has not yet been evaluated across the complete test dataset.
- Real-world testing with actual supermarket checkout data has not yet been performed.

## 5. Iteration Log

| Date | What Changed | Result | What I Learned |
|---|---|---|---|
| 2026-11-05 | Evaluated YOLOv8n, YOLO11n, and Faster R-CNN using the same 20-image dataset. | YOLO11n MAE: 2.40, RMSE: 2.966 | YOLO11n provided the lowest average counting error and fastest inference time. |
| Milestone 2 | Developed a custom YOLO trolley detection model. | Precision: 91.20%, mAP50: 91.54% | A custom-trained model can identify shopping trolleys in the test dataset. |
| Milestone 2 | Connected person detection, trolley detection, queue analysis, and waiting time estimation. | Successfully generated an annotated image and sample queue analysis. | Connecting the modules provides the foundation for a complete Lane Radar prototype. |
| Milestone 2 | Tested a higher trolley detection confidence threshold on a sample image. | One false-positive detection was removed in the tested sample. | A larger evaluation is needed before claiming an overall improvement. |

## 6. Limitations and Future Improvements

Although the current prototype provides a working foundation, several features still need improvement.

**Trolley Fullness Classification**

The system currently detects shopping trolleys but does not classify them as light, half-filled, or full. This feature could help improve waiting time estimates because customers with more items may take longer at checkout.

**Grocery Item Detection**

Initial experiments using a pretrained YOLO11n model were unsuccessful. A more suitable dataset and a model trained specifically for grocery products may be needed.

**Waiting Time Accuracy**

The current waiting time is calculated using an assumed average of 2.5 minutes per person. Future versions should use actual checkout data to make the estimation more realistic.

**User Interface**

The current prototype runs through the Python terminal. A graphical interface could make it easier for supermarket staff or customers to interact with the system.

**Larger Evaluation Dataset**

More supermarket images from different environments should be collected to test the reliability of the models under different lighting conditions, camera angles, and queue sizes.

## 7. Conclusion

During Milestone 1, I compared three pretrained object detection models to identify a suitable model for counting people in supermarket checkout images. YOLO11n was selected because it achieved the lowest MAE and RMSE and the fastest inference time among the evaluated models.

During Milestone 2, I developed a working prototype by connecting person detection, custom trolley detection, queue analysis, and waiting time estimation.

The prototype can process a supermarket image, count detected people and trolleys, classify the queue, estimate a basic waiting time, and generate an annotated output image.

The current implementation is an initial working version rather than a complete supermarket deployment system. Further work is needed to improve waiting time accuracy, integrate trolley fullness classification, evaluate changes using the full test dataset, and develop a user-friendly interface.

Overall, Milestone 2 helped move Lane Radar from individual model experiments towards a connected working prototype.
