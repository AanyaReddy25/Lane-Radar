# Lane Radar
## Smart Queue and Checkout Time Estimation

## 1. Project Overview

Lane Radar is a computer vision project designed to analyze supermarket checkout queues and estimate how long customers may need to wait before reaching the checkout counter.

The main idea is to help customers identify less crowded checkout lanes by detecting people and shopping trolleys and using this information to estimate queue length and waiting time.

During Milestone 1, I focused on evaluating pretrained object detection models to identify people in supermarket checkout images. For Milestone 2, I developed a working image-based prototype by integrating person detection, custom trolley detection, trolley fullness classification using ResNet18, queue analysis, and waiting time estimation.

The current prototype takes a supermarket image as input and produces an analysis of the detected people, trolleys, queue status, and estimated waiting time.

## 2. Approach

### 2.1 Overall Approach

Lane Radar uses a computer vision-based approach to analyze supermarket checkout images and estimate customer waiting times.

The project is developed using multiple components that perform separate tasks before their outputs are combined into one pipeline.

The main components are:

1. Person Detection
2. Trolley Detection
3. Trolley Fullness Classification
4. Queue Analysis
5. Waiting Time Estimation
6. Result Visualization

The project uses pretrained object detection models for person detection and a custom-trained YOLO model for trolley detection. A ResNet18 classification model is used to classify the detected trolleys based on their fullness.

The detection and classification results are passed to the queue analysis and time estimation modules to generate the final output.

### 2.2 Person Detection

For person detection, I initially evaluated three pretrained object detection models:

- YOLOv8n
- YOLO11n
- Faster R-CNN ResNet50 FPN

All three models were tested using the same 20 supermarket checkout images with manually assigned ground-truth people counts.

YOLO11n was selected for the working prototype because it achieved the lowest MAE and RMSE among the evaluated models and had the fastest average inference time.

The selected model is used to detect and count people in the input image.

### 2.3 Trolley Detection

A custom YOLO model was developed to detect shopping trolleys in supermarket images.

The model was trained using a trolley dataset containing 2,793 images and 3,571 trolley bounding boxes. It was evaluated on a separate test set containing 280 images and 364 trolley instances.

The test results were:

| Metric | Result |
|---|---:|
| Precision | 91.20% |
| Recall | 82.14% |
| mAP50 | 91.54% |
| mAP50-95 | 71.92% |
| Inference time | 5.5 ms per image |

The trained model is stored in `milestone2/models/trolley_model.pt` and is used by the integrated prototype.

### 2.4 Trolley Fullness Classification

An additional feature was developed to classify shopping trolleys based on how full they are.

Initially, the project focused on detecting the presence of trolleys. However, detecting a trolley alone does not provide enough information to estimate checkout time because customers with different quantities of groceries may require different amounts of time.

To address this, I manually labelled 100 trolley images and organized them into three categories:

- Light
- Half-filled
- Full

The dataset was divided into training, validation, and testing sets.

| Dataset Split | Number of Images |
|---|---:|
| Training | 70 |
| Validation | 15 |
| Testing | 15 |
| Total | 100 |

A ResNet18 image classification model was trained using this dataset.

The V2 model achieved the following results:

- Test accuracy: 93.33%
- Best validation accuracy: 73.33%

The model predicts the fullness category of each detected trolley and also provides a confidence score.

The trained model is stored in `milestone2/models/trolley_fullness_model_v2.pth`.

The classification model is integrated into the trolley detection component. This means that once a trolley is detected, its cropped image is passed to the ResNet18 model for fullness classification.

The test accuracy should be interpreted carefully because the test dataset contains only 15 images.

### 2.5 Queue Analysis

After person and trolley detection, the system passes the detection results to the queue analysis module.

The current implementation uses the number of detected people to determine queue length and classify the queue.

The queue categories are:

- No Queue: 0 people
- Short Queue: 1–3 people
- Medium Queue: 4–6 people
- Long Queue: More than 6 people

Although trolley detections and fullness classifications are available, the current queue analysis does not yet associate individual people with specific trolleys or separate multiple checkout lanes.

### 2.6 Waiting Time Estimation

The waiting time estimation method was updated to use the predicted fullness of shopping trolleys rather than applying the same checkout duration to every customer.

The current assumed checkout times are:

| Trolley Category | Estimated Checkout Time |
|---|---:|
| Light | 1.75 minutes |
| Half-filled | 4.5 minutes |
| Full | 8 minutes |

The system adds the estimated checkout times of the classified trolleys.

For people without an associated detected trolley, the system uses 1.75 minutes as a fallback estimate per person.

The calculation is based on the following assumptions:

- Each detected trolley represents one customer.
- Each fullness category has an assumed checkout duration.
- People without a classified trolley use the Light category duration.
- The customers are assumed to be served sequentially.

These values are assumptions used for the prototype and have not yet been validated against actual supermarket checkout timestamps. Therefore, the result is an approximate waiting-time estimate rather than a measured prediction.

### 2.7 Alternatives Considered

During development, different approaches were considered and tested.

**Pretrained object detection models**

YOLOv8n, YOLO11n, and Faster R-CNN ResNet50 FPN were evaluated for person detection.

YOLO11n was selected because it achieved the lowest MAE of 2.40 and RMSE of 2.966, along with the fastest average inference time of 0.1209 seconds per image.

Although YOLOv8n achieved better exact-match and within-±1 accuracy, YOLO11n provided lower average counting error and faster processing.

**Grocery item detection**

An initial experiment was conducted using a pretrained YOLO11n model to identify grocery items inside trolleys. However, the model did not successfully detect the required grocery objects in the tested images.

Instead of continuing with an unsuitable general-purpose model, I explored classifying the overall trolley fullness using a manually labelled dataset and ResNet18.

This provided a more direct approach for the current project objective.

**Trolley fullness classification**

A classification-based approach was selected instead of relying on individual grocery item detection. It allows the system to classify the overall appearance of a trolley into Light, Half-filled, or Full categories.

Further evaluation with a larger and more diverse dataset is required.

### 2.8 Use of AI Coding Tools

AI coding tools were used as development assistance during the implementation of Lane Radar.

They were particularly useful for:

- Understanding and organizing the project into separate Python modules.
- Writing and debugging PyTorch and YOLO-related code.
- Integrating the trolley detection and fullness classification models.
- Understanding model evaluation results and identifying possible improvements.
- Debugging errors during model training and testing.

However, AI-generated code was not accepted without testing. Some suggestions required corrections when they did not match the actual project structure, model paths, or expected output.

For example, during the integration of the fullness classifier, the model loading and prediction logic had to be adjusted to work with the existing trolley detection pipeline. The final implementation was tested using supermarket images to check whether the predicted fullness categories and estimated waiting times were being generated correctly.

**AI assistance evidence**

The following evidence should be included:
![Computer Vision Analysis](ai-evidence/screenshot1.png)

![Dataset Debugging](ai-evidence/screenshot2.png)

## 3. System Architecture

### 3.1 Architecture Overview

Lane Radar follows a modular architecture in which each component performs a specific task.

The current application is image-based. The user provides a supermarket checkout image through the Python terminal, and the system processes it using the person detection, trolley detection, and fullness classification models.

The outputs are then passed to the queue analysis and waiting time estimation modules.

Finally, the system displays the analysis and saves an annotated image.

### 3.2 System Architecture Diagram

```text
                 USER
                   |
                   v
         Supermarket Image Input
                   |
                   v
           Image Validation
          (Path and Read Check)
                   |
                   v
             Image Loading
                   |
          +--------+---------+
          |                  |
          v                  v
   Person Detection     Trolley Detection
      YOLO11n           Custom YOLO Model
          |                  |
          v                  v
    People Count       Detected Trolley
                             |
                             v
                    Trolley Image Cropping
                             |
                             v
                   Fullness Classification
                         ResNet18
                             |
                             v
                 Light / Half-filled / Full
          |                  |
          +--------+---------+
                   |
                   v
              Queue Analysis
                   |
                   v
              Queue Category
                   |
                   v
          Waiting Time Estimation
                   |
                   v
              Final Results
                   |
          +--------+---------+
          |                  |
          v                  v
     Terminal Output   Annotated Image
                       (Saved to Results)
```

### 3.3 Description of System Components

| Component | Technology | Purpose |
|---|---|---|
| Image Input | Python terminal | Accepts the supermarket image path from the user |
| Image Validation | Python and OpenCV | Checks whether the image exists and can be read |
| Person Detection | YOLO11n | Detects and counts people |
| Trolley Detection | Custom YOLO model | Detects shopping trolleys |
| Image Cropping | OpenCV | Extracts detected trolley regions for classification |
| Fullness Classification | ResNet18 and PyTorch | Classifies trolleys as Light, Half-filled, or Full |
| Queue Analysis | Python | Determines queue length and category |
| Time Estimation | Python | Calculates approximate checkout waiting time |
| Result Visualization | OpenCV | Draws bounding boxes and labels |
| Output Storage | Local file system | Saves the annotated result image |

### 3.4 Data Flow

The system begins when the user enters the path of a supermarket checkout image.

First, the application checks whether the image path is valid and whether the image can be loaded.

The image is then passed to two detection components. YOLO11n detects people, while the custom YOLO model identifies shopping trolleys.

For each detected trolley, the corresponding image region is extracted and passed to the ResNet18 classifier. The classifier predicts its fullness category and confidence score.

The detection and classification results are then passed to the queue analysis and time estimation modules.

Finally, the system generates the analysis, displays the results in the terminal, and saves an annotated image in the results directory.

The waiting-time estimation module uses the detected people count and trolley fullness predictions to calculate an approximate waiting time. Since individual people are not directly matched to specific trolleys, the system uses a fallback duration for people without a corresponding detected trolley.

### 3.5 Error Handling and Guardrails

The current prototype includes basic input validation to prevent processing invalid image inputs.

The system checks whether the supplied image path exists and whether OpenCV can successfully read the image before continuing with detection.

If the image cannot be loaded, the application reports the problem instead of continuing with invalid image data.

The application also uses model-loading checks and prediction handling within the individual components to help identify problems during execution.

These mechanisms are basic input and failure-handling measures. The system does not currently include authentication, a web API, a database, or a graphical user interface because it operates as a local Python application.

### 3.6 Current Architecture Limitations

The current architecture processes one uploaded image at a time.

Person detection currently counts all detected people in the image, including background shoppers and cashiers. Multiple checkout lanes may also be combined into a single queue.

The system does not yet associate each person with a particular trolley. The waiting-time calculation therefore relies on assumptions when matching people and trolley detections.

A future improvement is to introduce Region of Interest (ROI)-based queue detection so that only people inside the actual checkout waiting areas are counted.

## 4. Evaluation Methodology and Results

### 4.1 Evaluation Methodology

Lane Radar was evaluated at different stages of development.

The evaluation included:

1. Person detection model comparison.
2. Custom trolley detection evaluation.
3. Trolley fullness classification evaluation.
4. Integrated pipeline testing.

Each component was evaluated using metrics appropriate to its task.

The person detection models were evaluated using manually assigned ground-truth people counts. The trolley detection model was evaluated using object detection metrics, while the fullness classifier was evaluated using classification accuracy and per-class performance.

### 4.2 Milestone 1 Baseline: Person Detection

The initial evaluation dataset contained 20 supermarket checkout images with manually assigned ground-truth people counts.

The following metrics were used:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Exact Match Accuracy
- Within ±1 Accuracy
- Average Inference Time

The initial model comparison was:

| Model | MAE | RMSE | Exact Match (%) | Within ±1 (%) | Inference Time (s) |
|---|---:|---:|---:|---:|---:|
| YOLOv8n | 2.60 | 3.421 | 20.0 | 45.0 | 0.3191 |
| YOLO11n | 2.40 | 2.966 | 15.0 | 30.0 | 0.1209 |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 | 5.0 | 20.0 | 0.1664 |

YOLO11n achieved the lowest MAE and RMSE and the fastest average inference time. It was therefore selected for person detection in the working prototype.

YOLOv8n achieved better exact-match and within-±1 accuracy, showing that model selection involved considering more than one evaluation metric.

### 4.3 Trolley Detection Evaluation

The custom YOLO trolley detection model was evaluated on a separate test set containing 280 images and 364 trolley instances.

| Metric | Result |
|---|---:|
| Test Images | 280 |
| Trolley Instances | 364 |
| Precision | 91.20% |
| Recall | 82.14% |
| mAP50 | 91.54% |
| mAP50-95 | 71.92% |
| Inference Time | 5.5 ms per image |

The model achieved a precision of 91.20% and mAP50 of 91.54%.

However, its recall of 82.14% indicates that some trolley instances were missed during detection.

### 4.4 Trolley Fullness Classification Evaluation

The ResNet18 fullness classification model was trained using 100 manually labelled trolley images.

The dataset was divided into 70 training images, 15 validation images, and 15 test images.

The V2 model achieved the following results:

| Metric | Result |
|---|---:|
| Training Images | 70 |
| Validation Images | 15 |
| Test Images | 15 |
| Best Validation Accuracy | 73.33% |
| Test Accuracy | 93.33% |

The test classification report was:

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Full | 0.88 | 1.00 | 0.93 | 7 |
| Half-filled | 1.00 | 0.75 | 0.86 | 4 |
| Light | 1.00 | 1.00 | 1.00 | 4 |

The confusion matrix was:

```text
                 Predicted
              Full  Half  Light

Actual Full     7     0     0
Actual Half     1     3     0
Actual Light    0     0     4
```

The model correctly classified all Full and Light trolley images in the test set. One Half-filled trolley was incorrectly classified as Full.

Although the test accuracy was 93.33%, the validation accuracy was 73.33%. The difference and the small test set indicate that more data and additional testing are needed before drawing conclusions about real-world performance.

### 4.5 Confidence Threshold Experiment and Integrated Prototype Testing

#### Confidence Threshold Experiment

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

#### Integrated Prototype Testing

The integrated prototype was tested using supermarket checkout images.

The system performs the following operations:

- Detects people.
- Detects shopping trolleys.
- Classifies trolley fullness.
- Calculates queue length and queue category.
- Estimates checkout waiting time.
- Generates an annotated output image.

During testing, the system produced different results depending on the image.

Some tests produced reasonable trolley detections and fullness predictions. Other tests showed missed trolleys and incorrect people counts, particularly when background shoppers or cashiers were visible.

This testing helped identify limitations in the complete pipeline that were not visible when evaluating each model separately.

### 4.6 Iterations and Development Results

The project developed through multiple stages.

| Development Stage | What Changed | Evaluation or Result |
|---|---|---|
| Milestone 1 | Compared YOLOv8n, YOLO11n, and Faster R-CNN for people counting | YOLO11n achieved MAE 2.40 and RMSE 2.966 |
| Trolley Detection | Trained a custom YOLO model | Precision 91.20%, Recall 82.14%, mAP50 91.54% |
| Initial Integrated Prototype | Connected person detection, trolley detection, queue analysis, and time estimation | Successfully generated queue analysis and annotated images |
| Trolley Fullness V2 | Trained ResNet18 using 100 manually labelled trolley images | 93.33% test accuracy and 73.33% best validation accuracy |
| Updated Integrated Prototype | Connected the fullness classifier to trolley detection and updated waiting-time estimation | Generates fullness-based estimated checkout times |

The development stages show how the project progressed from individual model comparisons to a more complete integrated application.

### 4.7 Before-and-After Improvements

The initial prototype estimated waiting time using a fixed average of 2.5 minutes per person.

For example, seven detected people would result in an estimated waiting time of 17.5 minutes.

The updated prototype uses trolley fullness categories:

- Light: 1.75 minutes
- Half-filled: 4.5 minutes
- Full: 8 minutes

This provides a more detailed estimation method because the assumed checkout time changes according to the predicted trolley fullness.

However, this is a change in the estimation approach, not proof of improved real-world waiting-time accuracy. Actual checkout timestamps are needed to measure whether the new method produces more accurate waiting-time predictions.

### 4.8 Evaluation Limitations and Underperformance

The current evaluation has several limitations.

- The person detection evaluation dataset contains only 20 images.
- The trolley fullness dataset contains only 100 images, with just 15 images in the test set.
- The fullness model has a lower validation accuracy than test accuracy, so additional evaluation is required.
- The person detector counts background shoppers and cashiers along with people waiting in queues.
- Multiple checkout lanes may be combined into one queue.
- The trolley detector may miss partially hidden or unusually positioned trolleys.
- Fullness predictions may be affected by perspective, occlusion, and image quality.
- The system does not yet associate each person with a specific trolley.
- Waiting-time estimates are based on assumed checkout durations rather than actual checkout records.

The current results demonstrate that the individual models and integrated pipeline are functioning, but further work is needed to establish reliability in real supermarket environments.

## 5. Iteration Log

| Date | What Changed | Result | What I Learned |
|---|---|---|---|
| 2026-11-05 | Evaluated YOLOv8n, YOLO11n, and Faster R-CNN using the same 20-image dataset. | YOLO11n MAE: 2.40, RMSE: 2.966 | YOLO11n provided the lowest average counting error and fastest inference time. |
| 2026-11-27 | Developed a custom YOLO trolley detection model. | Precision: 91.20%, Recall: 82.14%, mAP50: 91.54% | A custom-trained model can identify shopping trolleys in the test dataset. |
| 2026-11-27 | Integrated person detection, trolley detection, queue analysis, and waiting time estimation into one image-based pipeline. | Successfully generated queue analysis, waiting time estimates, and annotated output images. | Connecting the modules provides the foundation for a complete Lane Radar prototype. |
| 2026-11-27 | Integrated the ResNet18 trolley fullness classifier and updated the waiting-time estimation method. | Achieved 93.33% test accuracy on 15 test images. The system now estimates time using Light, Half-filled, and Full trolley categories. | Trolley fullness provides a more detailed estimation approach, but actual checkout data is needed to validate waiting-time accuracy. |
| 2026-11-27 | Tested different trolley detection confidence thresholds. | One false-positive detection was removed in a tested sample image. | A larger evaluation is needed before claiming an overall improvement. |

**Note:** The November 27 dates represent the Milestone 2 commit date in Git history, not separately verified dates for each individual change.

## 6. Limitations and Future Improvements

Although the current prototype integrates person detection, trolley detection, trolley fullness classification, queue analysis, and waiting time estimation, several areas still need improvement.

**Person Detection and Queue Identification**

The current system counts all detected people in the image, including background shoppers and cashiers. It may also combine multiple checkout lanes into one queue.

A future improvement is to implement Region of Interest (ROI)-based queue detection so that only people within the actual checkout waiting areas are counted.

**Trolley Detection**

The custom YOLO model sometimes misses shopping trolleys, particularly when they are partially hidden or viewed from unusual angles. More varied training images could help improve detection.

**Trolley Fullness Classification**

The ResNet18 model classifies trolleys into Light, Half-filled, and Full categories. However, the current dataset contains only 100 manually labelled images. A larger dataset with more variations in trolley contents, lighting, and camera angles is needed to improve reliability.

**Waiting Time Accuracy**

The current waiting-time estimation uses assumed checkout durations for each trolley fullness category. These values have not yet been validated using actual supermarket checkout timestamps. Future work should involve collecting real checkout data and comparing estimated waiting times with actual waiting times.

**Person-to-Trolley Association**

The current system does not associate each detected person with a specific trolley. Improving this association could make the waiting-time calculation more accurate.

**User Interface**

The current prototype runs through the Python terminal and accepts uploaded images. A graphical interface could make it easier for supermarket staff or customers to upload images and view the results.

**Larger Evaluation Dataset**

More supermarket images should be collected from different environments, camera angles, lighting conditions, and queue sizes to evaluate the system more reliably.

**Future Video-Based Analysis**

Although the current implementation is image-based, video-based queue monitoring could be explored as a future extension.

## 7. Conclusion

During Milestone 1, I evaluated three pretrained object detection models for counting people in supermarket checkout images. YOLO11n was selected for the working prototype because it achieved the lowest MAE and RMSE and the fastest inference time among the evaluated models.

During Milestone 2, the project was extended into an integrated image-based prototype. A custom YOLO model was developed for trolley detection, and a ResNet18 model was trained to classify trolley fullness into Light, Half-filled, and Full categories.

These components were integrated with person detection, queue analysis, and waiting-time estimation. The system can now process an uploaded supermarket image, detect people and trolleys, classify trolley fullness, estimate checkout waiting time, and generate an annotated output image.

The evaluation results show promising performance from the individual models. However, the small fullness classification dataset, missed trolley detections, background people, and assumed checkout durations remain important limitations.

Overall, Milestone 2 helped develop Lane Radar from individual model experiments into an integrated working prototype. Future improvements will focus on ROI-based queue detection, better person-to-trolley association, larger evaluation datasets, and validation using actual checkout data.