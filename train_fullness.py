
import os
import csv
import zipfile
import random
import shutil
import copy
import io

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from pathlib import Path
from PIL import Image

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
from torchvision.models import ResNet18_Weights

# =====================================================
# 1. SETTINGS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent

ZIP_PATH = Path(
    r"C:\Users\Aanya Reddy\Downloads\trolly pics.zip"
)

CSV_PATH = (
    PROJECT_DIR
    / "data"
    / "trolley_fullness"
    / "fullness_labels.csv"
)

DATASET_DIR = (
    PROJECT_DIR
    / "data"
    / "trolley_fullness"
    / "prepared_dataset"
)

MODEL_DIR = PROJECT_DIR / "milestone2" / "models"

RESULTS_DIR = (
    PROJECT_DIR
    / "milestone2"
    / "results"
    / "fullness_v2"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Full", "Half-filled", "Light"]

BATCH_SIZE = 8
EPOCHS = 25
LEARNING_RATE = 0.0001
RANDOM_SEED = 42
PATIENCE = 7

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# =====================================================
# 2. REPRODUCIBILITY
# =====================================================

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
torch.manual_seed(RANDOM_SEED)

if torch.cuda.is_available():
    torch.cuda.manual_seed_all(RANDOM_SEED)

print("=" * 55)
print("LANE RADAR - FULLNESS CLASSIFIER V2")
print("=" * 55)

print("Device:", DEVICE)

# =====================================================
# 3. CHECK FILES AND LABELS
# =====================================================

if not ZIP_PATH.exists():
    raise FileNotFoundError(f"ZIP not found: {ZIP_PATH}")

if not CSV_PATH.exists():
    raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

required_columns = {"image_path_in_zip", "label"}

if not required_columns.issubset(df.columns):
    raise ValueError("Required CSV columns are missing.")

if df["image_path_in_zip"].duplicated().any():
    raise ValueError("Duplicate image paths found.")

if not set(df["label"]).issubset(set(CLASSES)):
    raise ValueError("Unexpected label found.")

if len(df) != 100:
    raise ValueError(f"Expected 100 labels, found {len(df)}.")

print("\nUpdated label distribution:")
print(df["label"].value_counts())

# =====================================================
# 4. CREATE THE SAME DATASET SPLIT
# =====================================================

train_df, remaining_df = train_test_split(
    df,
    test_size=0.30,
    random_state=RANDOM_SEED,
    stratify=df["label"]
)

val_df, test_df = train_test_split(
    remaining_df,
    test_size=0.50,
    random_state=RANDOM_SEED,
    stratify=remaining_df["label"]
)

splits = {
    "train": train_df,
    "val": val_df,
    "test": test_df
}

print("\nDataset split:")

for name, split_df in splits.items():
    print(f"{name.upper()}: {len(split_df)}")
    print(split_df["label"].value_counts().to_dict())

# =====================================================
# 5. PREPARE IMAGES FROM ZIP
# =====================================================

with zipfile.ZipFile(ZIP_PATH, "r") as archive:

    available_files = set(archive.namelist())

    missing = [
        path for path in df["image_path_in_zip"]
        if path not in available_files
    ]

    if missing:
        raise FileNotFoundError(
            f"Missing images: {missing[:5]}"
        )

    if DATASET_DIR.exists():
        shutil.rmtree(DATASET_DIR)

    for split_name, split_df in splits.items():

        for class_name in CLASSES:

            folder = DATASET_DIR / split_name / class_name
            folder.mkdir(parents=True, exist_ok=True)

        for index, row in split_df.iterrows():

            image_path = row["image_path_in_zip"]
            label = row["label"]

            image_bytes = archive.read(image_path)

            image = Image.open(
                io.BytesIO(image_bytes)
            ).convert("RGB")

            output_path = (
                DATASET_DIR
                / split_name
                / label
                / f"image_{index}.jpg"
            )

            image.save(output_path, "JPEG", quality=95)

print("\nImages prepared successfully.")

# =====================================================
# 6. IMAGE TRANSFORMATIONS
# =====================================================

train_transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.RandomResizedCrop(
        224,
        scale=(0.85, 1.0)
    ),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(
        brightness=0.15,
        contrast=0.15,
        saturation=0.10
    ),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

evaluation_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# =====================================================
# 7. LOAD DATASETS
# =====================================================

train_dataset = datasets.ImageFolder(
    DATASET_DIR / "train",
    transform=train_transform
)

val_dataset = datasets.ImageFolder(
    DATASET_DIR / "val",
    transform=evaluation_transform
)

test_dataset = datasets.ImageFolder(
    DATASET_DIR / "test",
    transform=evaluation_transform
)

class_to_idx = train_dataset.class_to_idx

print("\nClass mapping:", class_to_idx)

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

# =====================================================
# 8. CALCULATE CLASS WEIGHTS
# =====================================================

class_counts = np.bincount(
    [label for _, label in train_dataset.samples],
    minlength=len(CLASSES)
)

class_weights = len(train_dataset) / (
    len(CLASSES) * class_counts
)

class_weights = torch.tensor(
    class_weights,
    dtype=torch.float32
).to(DEVICE)

print("\nTraining class counts:", class_counts)
print("Class weights:", class_weights.cpu().numpy())

# =====================================================
# 9. LOAD RESNET18
# =====================================================

print("\nLoading pretrained ResNet18...")

model = models.resnet18(
    weights=ResNet18_Weights.DEFAULT
)

# Freeze early feature extraction layers
for parameter in model.parameters():
    parameter.requires_grad = False

# Fine-tune final feature extraction layer
for parameter in model.layer4.parameters():
    parameter.requires_grad = True

# Replace classification layer
input_features = model.fc.in_features

model.fc = nn.Sequential(
    nn.Dropout(p=0.30),
    nn.Linear(input_features, len(CLASSES))
)

model = model.to(DEVICE)

criterion = nn.CrossEntropyLoss(
    weight=class_weights
)

optimizer = torch.optim.AdamW(
    filter(
        lambda p: p.requires_grad,
        model.parameters()
    ),
    lr=LEARNING_RATE,
    weight_decay=0.01
)

scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer,
    mode="min",
    factor=0.5,
    patience=3
)

# =====================================================
# 10. TRAINING FUNCTION
# =====================================================

def run_epoch(loader, training=False):

    if training:
        model.train()
    else:
        model.eval()

    total_loss = 0
    correct = 0
    total = 0

    for images, labels in loader:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        if training:
            optimizer.zero_grad()

        with torch.set_grad_enabled(training):

            outputs = model(images)

            loss = criterion(outputs, labels)

            if training:
                loss.backward()
                optimizer.step()

        total_loss += loss.item() * images.size(0)

        predictions = outputs.argmax(dim=1)

        correct += (
            predictions == labels
        ).sum().item()

        total += labels.size(0)

    average_loss = total_loss / total
    accuracy = correct / total

    return average_loss, accuracy

# =====================================================
# 11. TRAIN MODEL
# =====================================================

best_val_accuracy = -1
best_weights = None
epochs_without_improvement = 0

history = []

checkpoint_path = (
    MODEL_DIR / "trolley_fullness_model_v2.pth"
)

print("\nStarting V2 training...\n")

for epoch in range(EPOCHS):

    train_loss, train_accuracy = run_epoch(
        train_loader,
        training=True
    )

    val_loss, val_accuracy = run_epoch(
        val_loader,
        training=False
    )

    scheduler.step(val_loss)

    current_lr = optimizer.param_groups[0]["lr"]

    history.append({
        "epoch": epoch + 1,
        "train_loss": train_loss,
        "train_accuracy": train_accuracy,
        "val_loss": val_loss,
        "val_accuracy": val_accuracy,
        "learning_rate": current_lr
    })

    print(
        f"Epoch [{epoch + 1}/{EPOCHS}] "
        f"Train Loss: {train_loss:.4f} | "
        f"Train Acc: {train_accuracy:.4f} | "
        f"Val Loss: {val_loss:.4f} | "
        f"Val Acc: {val_accuracy:.4f} | "
        f"LR: {current_lr:.6f}"
    )

    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy

        best_weights = copy.deepcopy(
            model.state_dict()
        )

        torch.save({
            "model_state_dict": best_weights,
            "classes": train_dataset.classes,
            "class_to_idx": class_to_idx,
            "best_val_accuracy": best_val_accuracy
        }, checkpoint_path)

        epochs_without_improvement = 0

    else:

        epochs_without_improvement += 1

    if epochs_without_improvement >= PATIENCE:

        print("\nEarly stopping triggered.")
        break

# =====================================================
# 12. SAVE TRAINING HISTORY
# =====================================================

history_df = pd.DataFrame(history)

history_df.to_csv(
    RESULTS_DIR / "training_history_v2.csv",
    index=False
)

print("\nTraining history saved.")

# =====================================================
# 13. LOAD BEST MODEL
# =====================================================

if best_weights is None:
    raise RuntimeError("No valid model checkpoint created.")

model.load_state_dict(best_weights)
model.eval()

# =====================================================
# 14. TEST EVALUATION
# =====================================================

actual_labels = []
predicted_labels = []

with torch.no_grad():

    for images, labels in test_loader:

        images = images.to(DEVICE)

        outputs = model(images)

        predictions = outputs.argmax(dim=1).cpu()

        actual_labels.extend(labels.numpy())
        predicted_labels.extend(predictions.numpy())

class_names = test_dataset.classes

print("\n" + "=" * 55)
print("V2 FINAL TEST RESULTS")
print("=" * 55)

print(
    classification_report(
        actual_labels,
        predicted_labels,
        labels=list(range(len(class_names))),
        target_names=class_names,
        zero_division=0
    )
)

print("\nConfusion Matrix:")

print(
    confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=list(range(len(class_names)))
    )
)

test_accuracy = np.mean(
    np.array(actual_labels) == np.array(predicted_labels)
)

print(f"\nTest Accuracy: {test_accuracy * 100:.2f}%")

print(
    f"Best Validation Accuracy: "
    f"{best_val_accuracy * 100:.2f}%"
)

# =====================================================
# 15. SAVE PREDICTIONS
# =====================================================

test_results = pd.DataFrame({
    "actual": [
        class_names[index]
        for index in actual_labels
    ],
    "predicted": [
        class_names[index]
        for index in predicted_labels
    ]
})

test_results.to_csv(
    RESULTS_DIR / "test_predictions_v2.csv",
    index=False
)

# =====================================================
# 16. FINISHED
# =====================================================

print("\n" + "=" * 55)
print("V2 TRAINING COMPLETED")
print("=" * 55)

print("Model:", checkpoint_path)
print("Results:", RESULTS_DIR)
print("Prepared dataset:", DATASET_DIR)
