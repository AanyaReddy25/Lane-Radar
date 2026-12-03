# Lane Radar – Smart Queue and Checkout Time Estimation

## 1. Problem and Motivation

Supermarket customers often spend time waiting in checkout queues without knowing which checkout lane may be faster. This can make the shopping experience inconvenient, especially during busy periods.

Lane Radar aims to help customers understand checkout queue conditions by analyzing supermarket images. It detects people and shopping trolleys, classifies trolley fullness, and estimates approximate checkout waiting time.

The project developed from an initial person-detection model evaluation into an integrated application with a React dashboard and FastAPI backend.

The main objectives are:

- Detect people in supermarket checkout images.
- Detect shopping trolleys.
- Classify trolley fullness.
- Analyze queue conditions.
- Estimate approximate checkout waiting time.
- Allow users to correct incorrect detections.
- Display the results through a simple dashboard.

## 2. Approach

### 2.1 Overall Approach

Lane Radar uses a multi-stage computer vision and deep learning pipeline.

The main components are:

1. Person detection using YOLO11n.
2. Trolley detection using a custom-trained YOLO model.
3. Trolley fullness classification using ResNet18.
4. Image processing using OpenCV.
5. Queue analysis using Python.
6. Checkout waiting-time estimation.
7. User correction and result recalculation through the web application.

The outputs from the individual models are combined to generate an approximate queue analysis.

**Course technique requirement:** The current implementation uses computer vision and deep learning. These methods should not be described as prompt engineering, RAG, agent/tool use, or foundation-model integration unless an additional qualifying component is implemented. This section must be updated after confirming the requirement with the instructor and implementing the selected technique, if required.

### 2.2 Person Detection

Three pretrained object detection models were evaluated:

- YOLOv8n
- YOLO11n
- Faster R-CNN ResNet50 FPN

The models were evaluated using the same 20 supermarket checkout images with manually assigned ground-truth people counts.

YOLO11n was selected for the integrated prototype because it achieved the lowest MAE and RMSE among the evaluated models and offered relatively fast inference.

### 2.3 Trolley Detection

A custom YOLO model was trained to detect shopping trolleys.

The training dataset contained 2,793 images and 3,571 trolley bounding boxes. The separate test set contained 280 images and 364 trolley instances.

| Metric         |       Result |
| -------------- | -----------: |
| Precision      |       91.20% |
| Recall         |       82.14% |
| mAP50          |       91.54% |
| mAP50-95       |       71.92% |
| Inference time | 5.5 ms/image |

The trained model is stored at `milestone2/models/trolley_model.pt`.

### 2.4 Trolley Fullness Classification

Detecting the presence of a trolley alone does not provide enough information for estimating checkout time. A trolley containing only a few items may take less time to process than a full trolley.

To address this, 100 trolley images were manually labelled into three categories:

- Light
- Half-filled
- Full

The dataset was divided into 70 training images, 15 validation images, and 15 test images.

A ResNet18 model was trained to classify the cropped trolley images.

| Metric                   | Result |
| ------------------------ | -----: |
| Training images          |     70 |
| Validation images        |     15 |
| Test images              |     15 |
| Best validation accuracy | 73.33% |
| Test accuracy            | 93.33% |

The trained model is stored at `milestone2/models/trolley_fullness_model_v2.pth`.

The test accuracy should be interpreted carefully because the test set is small.

### 2.5 Queue Analysis

The queue analysis module uses the detected people count to categorize the queue.

| Queue category | People detected |
| -------------- | --------------: |
| No Queue       |               0 |
| Short Queue    |             1–3 |
| Medium Queue   |             4–6 |
| Long Queue     |     More than 6 |

The current system does not yet separate multiple checkout lanes or associate every person with a specific trolley.

### 2.6 Waiting Time Estimation

The waiting-time estimation method uses assumed checkout durations for the trolley fullness categories.

| Trolley category | Assumed checkout time |
| ---------------- | --------------------: |
| Light            |          1.75 minutes |
| Half-filled      |           4.5 minutes |
| Full             |             8 minutes |

The system adds the assumed checkout durations of the classified trolleys. For people without an associated trolley, it uses 1.75 minutes as a fallback estimate per person.

These values are assumptions and have not been validated against actual supermarket checkout timestamps. Therefore, the result is an approximate estimate, not a verified prediction of actual waiting time.

### 2.7 Alternatives Considered

**Pretrained person detection models**

YOLOv8n, YOLO11n, and Faster R-CNN ResNet50 FPN were compared on the same evaluation dataset.

YOLO11n was selected based on its lower MAE and RMSE and its processing speed. YOLOv8n achieved better exact-match and within-±1 accuracy, so YOLO11n was not the best model on every metric.

**Grocery item detection**

An initial experiment attempted to detect grocery items inside trolleys using a pretrained YOLO11n model. The model did not reliably identify the required grocery objects in the tested images.

The project therefore moved towards classifying the overall trolley fullness instead of relying on individual grocery item detection.

**Trolley fullness classification**

A classification-based approach was selected because it directly represents the overall trolley load. The three categories provide information that can be used by the waiting-time estimation component.

Further evaluation with a larger and more diverse dataset is still required.

### 2.8 Use of AI Coding Tools

AI coding tools were used as development assistance during the project.

They helped with:

- Organizing the project into separate modules.
- Debugging Python, YOLO, and PyTorch code.
- Understanding evaluation metrics.
- Debugging errors during model training and testing.
- Developing and connecting the frontend and backend.

AI-generated suggestions were checked and modified when they did not match the actual project structure or expected outputs. For example, model-loading and prediction code needed adjustments to connect the ResNet18 classifier with the trolley detection pipeline.

Evidence screenshots from genuine development conversations should be included in the `ai-evidence/` folder. These should demonstrate important design decisions, debugging, and code integration.

## 3. System Architecture

### 3.1 Architecture Overview

Lane Radar uses a frontend-backend architecture.

The frontend is developed using React and Vite. It allows users to upload supermarket images, view the analysis, and correct detected values.

The backend is developed using FastAPI. It receives uploaded images, validates the inputs, runs the computer vision pipeline, and returns the results to the frontend.

### 3.2 Architecture Diagram

                         USER
                           |
                           v
        +----------------------------------+
        |          FRONTEND LAYER          |
        |          React.js + Vite         |
        |                                  |
        |  • Welcome Page                  |
        |  • Image Upload                  |
        |  • Results Dashboard             |
        |  • Review AI Detection           |
        |  • Manual Corrections            |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |  FRONTEND-BACKEND COMMUNICATION  |
        |          REST API                |
        |                                  |
        |  • Image Upload Request          |
        |  • API Configuration             |
        |  • JSON Communication            |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |          BACKEND LAYER           |
        |          Python + FastAPI        |
        |                                  |
        |  • Request Handling              |
        |  • Image Validation              |
        |  • Temporary Image Storage       |
        |  • Response Generation           |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |        AI PROCESSING LAYER       |
        |                                  |
        |  1. PEOPLE DETECTION             |
        |     YOLO11n                      |
        |     • People Count               |
        |     • Bounding Boxes             |
        |                                  |
        |  2. TROLLEY DETECTION            |
        |     Custom YOLO Model            |
        |     • Trolley Detection          |
        |                                  |
        |  3. FULLNESS CLASSIFICATION      |
        |     ResNet18                     |
        |     • Full                       |
        |     • Half-filled                |
        |     • Light                      |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |         IMAGE ANNOTATION         |
        |         OpenCV                   |
        |                                  |
        |  • Draw People Boxes             |
        |  • Draw Trolley Boxes            |
        |  • Add Detection Labels          |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |    QUEUE ANALYSIS AND            |
        |    TIME ESTIMATION LAYER         |
        |                                  |
        |  • QueueAnalyzer                 |
        |  • TimeEstimator                 |
        |  • Queue Length                  |
        |  • Queue Category                |
        |  • Estimated Waiting Time        |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |         RESULTS GENERATION       |
        |         FastAPI                  |
        |                                  |
        |  • People Count                  |
        |  • Trolley Count                 |
        |  • Fullness Counts               |
        |  • Queue Category                |
        |  • Waiting-Time Estimate         |
        |  • Annotated Image               |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |        RESULTS DASHBOARD         |
        |        React.js                  |
        |                                  |
        |  • Display AI Results            |
        |  • Display Annotated Image       |
        |  • Allow Manual Corrections      |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |        MANUAL CORRECTIONS        |
        |                                  |
        |  • Correct People Count          |
        |  • Correct Trolley Count         |
        |  • Update Fullness Category      |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |        POST /recalculate         |
        |        FastAPI                   |
        |                                  |
        |  • Receive Corrected Values      |
        |  • Validate Corrections          |
        |  • Recalculate Waiting Time      |
        +----------------------------------+
                           |
                           v
        +----------------------------------+
        |          UPDATED RESULTS         |
        |                                  |
        |  • Updated Waiting-Time Estimate |
        +----------------------------------+
                           |
                           |
                           +--------------------+
                                                |
                                                v
                                      RESULTS DASHBOARD

### 3.3 System Components

| Component               | Technology                   | Purpose                                                   |
| ----------------------- | ---------------------------- | --------------------------------------------------------- |
| Frontend                | React, Vite, JavaScript, CSS | Provides the user interface                               |
| Image upload            | React                        | Allows users to select and upload an image                |
| Backend API             | FastAPI                      | Receives requests and connects the application components |
| Image validation        | Python, OpenCV               | Checks uploaded image format, size, and readability       |
| Person detection        | YOLO11n                      | Detects and counts people                                 |
| Trolley detection       | Custom YOLO                  | Identifies shopping trolleys                              |
| Image cropping          | OpenCV                       | Extracts trolley regions                                  |
| Fullness classification | ResNet18, PyTorch            | Classifies trolley fullness                               |
| Queue analysis          | Python                       | Determines queue category                                 |
| Time estimation         | Python                       | Calculates approximate waiting time                       |
| Result visualization    | OpenCV                       | Generates annotated images                                |
| Evaluation              | Python, Pandas               | Measures model performance                                |

### 3.4 Data Flow

1. The user uploads a supermarket checkout image through the React dashboard.
2. The frontend sends the image to the FastAPI `/analyze` endpoint.
3. The backend validates the image before processing.
4. YOLO11n detects people in the image.
5. The custom YOLO model detects shopping trolleys.
6. OpenCV extracts trolley image regions.
7. ResNet18 classifies each detected trolley as Light, Half-filled, or Full.
8. The queue analysis and waiting-time estimation modules combine the outputs.
9. The backend returns the results and annotated image to the frontend.
10. The dashboard displays the analysis to the user.
11. If the user corrects the detected values, the frontend sends the updated counts to `/recalculate`, and the backend returns the revised estimate.

### 3.5 Error Handling and Guardrails

The backend includes input validation and error handling.

The `/analyze` endpoint checks that:

- The uploaded file is a JPG or PNG image.
- The file is not empty.
- The file does not exceed the 10 MB upload limit.
- OpenCV can successfully decode the image.

Temporary uploaded files are cleaned up after processing.

The `/recalculate` endpoint validates that corrected counts are nonnegative and that trolley fullness counts add up to the total trolley count.

These checks prevent invalid inputs from being processed as normal results. They do not guarantee that the model predictions themselves are correct.

The application also handles processing errors and returns an error response to the frontend.

## 4. Evaluation Methodology and Results

### 4.1 Evaluation Methodology

Lane Radar was evaluated at different stages of development:

1. Person detection model comparison.
2. Custom trolley detection evaluation.
3. Trolley fullness classification evaluation.
4. Confidence-threshold experiments.
5. Integrated prototype testing.
6. User-assisted correction demonstration.

The person-count evaluation uses 20 supermarket checkout images with manually assigned ground-truth counts.

The main person-count metrics are:

- **MAE:** Average absolute difference between predicted and actual people counts.
- **RMSE:** Penalizes larger counting errors.
- **Exact match:** Percentage of images with exactly correct counts.
- **Within ±1:** Percentage of images where the predicted count differs by no more than one person.
- **Inference time:** Average processing time per image.

The same core person-detection function is used by the evaluation script and application.

### 4.2 Milestone 1 Baseline: Person Detection

| Model                     |  MAE |  RMSE | Exact Match | Within ±1 | Average time |
| ------------------------- | ---: | ----: | ----------: | --------: | -----------: |
| YOLOv8n                   | 2.60 | 3.421 |         20% |       45% |     0.3191 s |
| YOLO11n                   | 2.40 | 2.966 |         15% |       30% |     0.1209 s |
| Faster R-CNN ResNet50 FPN | 7.45 | 9.521 |          5% |       20% |     0.1664 s |

YOLO11n achieved the lowest MAE and RMSE among the three models. YOLOv8n achieved better exact-match and within-±1 accuracy.

YOLO11n was selected because the project prioritized average counting error and inference speed.

### 4.3 Trolley Detection Evaluation

The custom trolley detector was evaluated on 280 test images containing 364 trolley instances.

| Metric         |       Result |
| -------------- | -----------: |
| Precision      |       91.20% |
| Recall         |       82.14% |
| mAP50          |       91.54% |
| mAP50-95       |       71.92% |
| Inference time | 5.5 ms/image |

The recall result indicates that some trolley instances were missed.

### 4.4 Trolley Fullness Classification Evaluation

The ResNet18 model was evaluated on 15 test images.

| Metric                   | Result |
| ------------------------ | -----: |
| Test accuracy            | 93.33% |
| Best validation accuracy | 73.33% |
| Test images              |     15 |

The model achieved good test accuracy on the small test set, but the difference between validation and test accuracy indicates that more data is needed to assess generalization.

### 4.5 Confidence Threshold Experiment

YOLO11n was evaluated using three confidence thresholds on the same 20-image dataset.

| Confidence threshold |  MAE |  RMSE | Exact match | Within ±1 | Average time |
| -------------------- | ---: | ----: | ----------: | --------: | -----------: |
| 0.25                 | 2.40 | 3.017 |         15% |       40% |     0.1929 s |
| 0.35                 | 2.55 | 3.640 |         20% |       55% |     0.2236 s |
| 0.50                 | 3.65 | 5.277 |         25% |       35% |     0.2277 s |

The 0.25 threshold produced the lowest MAE and RMSE and the fastest average inference time in these runs.

The 0.35 threshold achieved better exact-match and within-±1 accuracy, but its average error was higher. The 0.50 threshold produced the highest exact-match result but also the highest MAE and RMSE.

Therefore, the 0.25 threshold was retained for the current prototype based on the primary error metrics and processing time. These results show that increasing confidence does not necessarily improve overall counting performance.

### 4.6 Integrated Prototype and User Correction Demonstration

The integrated application was tested through the dashboard using a supermarket checkout image.

In one demonstration:

- The system initially detected 6 people.
- The actual checkout queue count was 4. The additional visible person was a photographer and was not part of the queue.
- The user corrected the people count to 4.
- The trolley count was changed from 3 to 4, with the additional Light trolley entered manually.
- The estimated waiting time changed from 22.25 minutes to 20.50 minutes.

This demonstrates the user correction and recalculation feature.

The 1.75-minute reduction is a change in the system's estimate after manual corrections. It does not demonstrate that the person detector itself became more accurate or that the revised estimate matches actual waiting time.

### 4.7 Iteration Log

| Stage                   | Change                                                   | Result or learning                               |
| ----------------------- | -------------------------------------------------------- | ------------------------------------------------ |
| Milestone 1             | Compared YOLOv8n, YOLO11n, and Faster R-CNN              | YOLO11n achieved the lowest MAE                  |
| Trolley detection       | Trained a custom YOLO model                              | Achieved 91.54% mAP50                            |
| Fullness classification | Trained ResNet18 using 100 labelled images               | Achieved 93.33% test accuracy                    |
| Integrated pipeline     | Connected detection, queue analysis, and time estimation | Generated combined results                       |
| Threshold experiment    | Tested confidence values 0.25, 0.35, and 0.50            | Lower threshold achieved the lowest MAE and RMSE |
| Web application         | Added React dashboard and FastAPI backend                | Enabled image uploads and visual result display  |
| User correction         | Added manual count corrections and recalculation         | Allowed users to correct some detection errors   |

### 4.8 Evaluation Limitations and Underperformance

The current evaluation has several limitations:

- The people-count dataset contains only 20 images.
- The fullness classification test set contains only 15 images.
- The person detector can count background shoppers and checkout staff.
- Multiple checkout lanes are not independently separated.
- Some trolley instances may be missed.
- Fullness classification can be affected by occlusion, perspective, and image quality.
- People are not individually associated with specific trolleys.
- Waiting-time calculations rely on assumed checkout durations.
- No real checkout timestamps have been used to validate the estimated waiting time.
- Manual corrections depend on the user's judgment.

The results demonstrate a functioning prototype, but additional evaluation is necessary before claiming reliable real-world waiting-time prediction.

## 5. Limitations

Lane Radar currently processes uploaded images rather than continuous live camera feeds.

The person-count evaluation dataset is small, and the model may miscount people in crowded or partially occluded scenes. The system also does not yet distinguish customers waiting in a particular checkout lane from background shoppers or staff.

Trolley detection and fullness classification have their own limitations. The fullness classifier was trained using only 100 labelled images, and its test set contains 15 images.

The waiting-time estimation method relies on assumed checkout durations. It does not use real transaction times, cashier speed, item scanning rates, or historical supermarket data.

The application does not currently separate multiple checkout lanes or associate each person with a particular trolley.

## 6. Reflection – What I Would Do Differently With More Time

With more development time, I would expand the evaluation datasets and include images from different supermarkets, camera angles, lighting conditions, and queue sizes.

I would also implement region-of-interest detection so the system counts only people waiting within a specific checkout lane instead of counting every visible person.

I would also collect real checkout timestamps and use them to validate and improve the waiting-time calculation rather than relying only on assumed checkout durations.

The frontend could be extended to support multiple checkout lanes and live camera input in a future version.