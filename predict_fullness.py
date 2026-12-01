
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image, ImageTk
from torchvision import models, transforms


# ==========================================
# 1. SETTINGS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    PROJECT_DIR
    / "milestone2"
    / "models"
    / "trolley_fullness_model_v2.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# ==========================================
# 2. CHECK MODEL
# ==========================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE,
    weights_only=False
)

CLASSES = checkpoint["classes"]
CLASS_TO_IDX = checkpoint["class_to_idx"]

print("Loaded classes:", CLASSES)
print("Device:", DEVICE)

# ==========================================
# 3. LOAD RESNET18 MODEL
# ==========================================

model = models.resnet18(weights=None)

input_features = model.fc.in_features

model.fc = nn.Sequential(
    nn.Dropout(p=0.30),
    nn.Linear(input_features, len(CLASSES))
)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model = model.to(DEVICE)
model.eval()

# ==========================================
# 4. IMAGE TRANSFORMATION
# ==========================================

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# ==========================================
# 5. PREDICTION FUNCTION
# ==========================================

def predict_image(image_path):

    image = Image.open(image_path).convert("RGB")

    image_tensor = transform(image).unsqueeze(0)
    image_tensor = image_tensor.to(DEVICE)

    with torch.no_grad():

        outputs = model(image_tensor)

        probabilities = torch.softmax(
            outputs,
            dim=1
        )[0]

        predicted_index = probabilities.argmax().item()

    predicted_class = CLASSES[predicted_index]

    confidence = probabilities[predicted_index].item() * 100

    results = {
        class_name: probabilities[index].item() * 100
        for index, class_name in enumerate(CLASSES)
    }

    return image, predicted_class, confidence, results


# ==========================================
# 6. CREATE APPLICATION
# ==========================================

root = tk.Tk()

root.title("Lane Radar - Fullness Prediction")
root.geometry("850x750")
root.minsize(700, 650)

root.configure(bg="#202124")

photo_reference = None

# ==========================================
# 7. TITLE
# ==========================================

title = tk.Label(
    root,
    text="LANE RADAR - TROLLEY FULLNESS PREDICTION",
    font=("Arial", 19, "bold"),
    bg="#202124",
    fg="white"
)

title.pack(pady=20)

subtitle = tk.Label(
    root,
    text="Select a trolley image to predict its fullness.",
    font=("Arial", 11),
    bg="#202124",
    fg="#bbbbbb"
)

subtitle.pack(pady=5)

# ==========================================
# 8. IMAGE DISPLAY
# ==========================================

image_frame = tk.Frame(
    root,
    bg="#303134",
    width=600,
    height=350
)

image_frame.pack(
    padx=25,
    pady=15,
    fill="both",
    expand=True
)

image_frame.pack_propagate(False)

image_label = tk.Label(
    image_frame,
    text="No image selected",
    bg="#303134",
    fg="white",
    font=("Arial", 14)
)

image_label.pack(
    fill="both",
    expand=True
)

# ==========================================
# 9. PREDICTION RESULTS
# ==========================================

result_label = tk.Label(
    root,
    text="Prediction will appear here.",
    font=("Arial", 17, "bold"),
    bg="#202124",
    fg="#8ab4f8"
)

result_label.pack(pady=10)

confidence_label = tk.Label(
    root,
    text="",
    font=("Arial", 12),
    bg="#202124",
    fg="white"
)

confidence_label.pack(pady=5)

probability_label = tk.Label(
    root,
    text="",
    font=("Arial", 11),
    bg="#202124",
    fg="#bbbbbb",
    justify="left"
)

probability_label.pack(pady=10)

# ==========================================
# 10. SELECT IMAGE
# ==========================================

def select_image():

    global photo_reference

    image_path = filedialog.askopenfilename(
        title="Select a trolley image",
        filetypes=[
            ("Image files", "*.jpg *.jpeg *.png *.webp"),
            ("All files", "*.*")
        ]
    )

    if not image_path:
        return

    try:

        image, prediction, confidence, probabilities = (
            predict_image(image_path)
        )

        # Display selected image
        display_image = image.copy()

        display_image.thumbnail(
            (550, 330),
            Image.Resampling.LANCZOS
        )

        photo_reference = ImageTk.PhotoImage(
            display_image
        )

        image_label.config(
            image=photo_reference,
            text=""
        )

        # Display prediction
        result_label.config(
            text=f"Predicted Fullness: {prediction}"
        )

        confidence_label.config(
            text=f"Prediction Confidence: {confidence:.2f}%"
        )

        probability_text = "\n".join(
            f"{name}: {value:.2f}%"
            for name, value in probabilities.items()
        )

        probability_label.config(
            text=probability_text
        )

        print("\nImage:", image_path)
        print("Prediction:", prediction)
        print("Confidence:", round(confidence, 2), "%")
        print("Probabilities:", probabilities)

    except Exception as error:

        messagebox.showerror(
            "Prediction Error",
            str(error)
        )


# ==========================================
# 11. SELECT BUTTON
# ==========================================

select_button = tk.Button(
    root,
    text="SELECT TROLLEY IMAGE",
    command=select_image,
    bg="#1976D2",
    fg="white",
    activebackground="#1565C0",
    activeforeground="white",
    font=("Arial", 13, "bold"),
    padx=25,
    pady=12,
    relief="flat",
    cursor="hand2"
)

select_button.pack(pady=15)

# ==========================================
# 12. FOOTER
# ==========================================

footer = tk.Label(
    root,
    text=f"Model: trolley_fullness_model_v2.pth | Device: {DEVICE}",
    font=("Arial", 9),
    bg="#202124",
    fg="#888888"
)

footer.pack(pady=10)

# ==========================================
# 13. START APPLICATION
# ==========================================

root.mainloop()
