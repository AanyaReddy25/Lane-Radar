
import os
import csv
import zipfile
import tkinter as tk
from pathlib import Path
from io import BytesIO
from datetime import datetime
from PIL import Image, ImageTk

# ==========================================
# 1. SETTINGS
# ==========================================

ZIP_PATH = r"C:\Users\Aanya Reddy\Downloads\trolly pics.zip"

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "data" / "trolley_fullness"
CSV_PATH = OUTPUT_DIR / "fullness_labels.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CLASSES = ["Light", "Half-filled", "Full"]
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

# ==========================================
# 2. LOAD IMAGES
# ==========================================

if not os.path.exists(ZIP_PATH):
    raise FileNotFoundError("Trolley ZIP file not found.")

archive = zipfile.ZipFile(ZIP_PATH, "r")

image_files = sorted([
    name for name in archive.namelist()
    if name.lower().endswith(EXTENSIONS)
    and not name.endswith("/")
])

if not image_files:
    raise ValueError("No images found in ZIP.")

# ==========================================
# 3. LOAD EXISTING LABELS
# ==========================================

labels = {}

if CSV_PATH.exists():

    with open(CSV_PATH, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            image_path = row.get("image_path_in_zip")
            label = row.get("label")

            if image_path in image_files and label in CLASSES:
                labels[image_path] = label

print("Images:", len(image_files))
print("Existing labels:", len(labels))

# Start reviewing from the beginning
current_index = 0

photo_reference = None

# ==========================================
# 4. SAVE CSV
# ==========================================

def save_labels():

    temporary_path = CSV_PATH.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "image_path_in_zip",
                "label",
                "labeled_at"
            ]
        )

        writer.writeheader()

        for image_path in image_files:

            if image_path in labels:

                writer.writerow({
                    "image_path_in_zip": image_path,
                    "label": labels[image_path],
                    "labeled_at": datetime.now().isoformat(
                        timespec="seconds"
                    )
                })

    os.replace(temporary_path, CSV_PATH)

# ==========================================
# 5. CREATE WINDOW
# ==========================================

root = tk.Tk()

root.title("Lane Radar - Fullness Label Review")
root.geometry("1000x850")
root.minsize(750, 650)
root.configure(bg="#202124")

# ==========================================
# 6. TITLE AND PROGRESS
# ==========================================

title = tk.Label(
    root,
    text="LANE RADAR - FULLNESS LABEL REVIEW",
    font=("Arial", 20, "bold"),
    bg="#202124",
    fg="white"
)
title.pack(pady=(12, 5))

progress_label = tk.Label(
    root,
    text="",
    font=("Arial", 13, "bold"),
    bg="#202124",
    fg="#8ab4f8"
)
progress_label.pack(pady=5)

image_name_label = tk.Label(
    root,
    text="",
    font=("Arial", 9),
    bg="#202124",
    fg="#bbbbbb",
    wraplength=900
)
image_name_label.pack(pady=3)

# ==========================================
# 7. IMAGE AREA
# ==========================================

image_frame = tk.Frame(
    root,
    bg="#303134",
    height=380
)

image_frame.pack(
    padx=20,
    pady=8,
    fill="both",
    expand=True
)

image_frame.pack_propagate(False)

image_label = tk.Label(
    image_frame,
    bg="#303134",
    fg="white"
)

image_label.pack(fill="both", expand=True)

# ==========================================
# 8. CURRENT LABEL STATUS
# ==========================================

status_label = tk.Label(
    root,
    text="",
    font=("Arial", 12, "bold"),
    bg="#202124",
    fg="#4caf50"
)

status_label.pack(pady=6)

# ==========================================
# 9. UPDATE PROGRESS
# ==========================================

def update_progress():

    completed = len(labels)
    total = len(image_files)

    progress_label.config(
        text=f"Reviewing image {current_index + 1} / {total} "
             f"| Labels saved: {completed} / {total}"
    )

# ==========================================
# 10. DISPLAY IMAGE
# ==========================================

def show_image():

    global photo_reference

    update_progress()

    image_path = image_files[current_index]

    try:

        image_bytes = archive.read(image_path)

        image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

        image.thumbnail(
            (850, 350),
            Image.Resampling.LANCZOS
        )

        photo_reference = ImageTk.PhotoImage(image)

        image_label.config(
            image=photo_reference,
            text=""
        )

        image_name_label.config(
            text=f"Image {current_index + 1}: {image_path}"
        )

        current_label = labels.get(image_path)

        if current_label:

            status_label.config(
                text=f"CURRENT LABEL: {current_label}",
                fg="#4caf50"
            )

        else:

            status_label.config(
                text="NOT LABELED YET",
                fg="#ffb74d"
            )

    except Exception as error:

        image_label.config(
            image="",
            text=f"Image error: {error}"
        )

# ==========================================
# 11. CHANGE LABEL AND MOVE FORWARD
# ==========================================

def select_label(new_label):

    global current_index

    image_path = image_files[current_index]

    labels[image_path] = new_label

    # Save immediately
    save_labels()

    if current_index < len(image_files) - 1:

        current_index += 1

        show_image()

    else:

        show_image()

        status_label.config(
            text="FINAL IMAGE REVIEWED! You can go back or finish.",
            fg="#4caf50"
        )

# ==========================================
# 12. NEXT IMAGE WITHOUT CHANGING LABEL
# ==========================================

def next_image():

    global current_index

    if current_index < len(image_files) - 1:

        current_index += 1
        show_image()

    else:

        status_label.config(
            text="You have reached the final image.",
            fg="#ffb74d"
        )

# ==========================================
# 13. PREVIOUS IMAGE
# ==========================================

def previous_image():

    global current_index

    if current_index > 0:

        current_index -= 1
        show_image()

# ==========================================
# 14. CATEGORY BUTTONS
# ==========================================

button_frame = tk.Frame(
    root,
    bg="#202124"
)

button_frame.pack(pady=10)

def make_button(text, color, label_value):

    return tk.Button(
        button_frame,
        text=text,
        command=lambda: select_label(label_value),
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Arial", 12, "bold"),
        width=14,
        height=2,
        relief="flat",
        cursor="hand2"
    )

make_button(
    "LIGHT",
    "#279B48",
    "Light"
).grid(row=0, column=0, padx=5)

make_button(
    "HALF-FILLED",
    "#08AFC4",
    "Half-filled"
).grid(row=0, column=1, padx=5)

make_button(
    "FULL",
    "#E99416",
    "Full"
).grid(row=0, column=2, padx=5)

# ==========================================
# 15. NAVIGATION BUTTONS
# ==========================================

navigation_frame = tk.Frame(
    root,
    bg="#202124"
)

navigation_frame.pack(pady=5)

tk.Button(
    navigation_frame,
    text="PREVIOUS",
    command=previous_image,
    bg="#555555",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=18,
    pady=8
).grid(row=0, column=0, padx=8)

tk.Button(
    navigation_frame,
    text="NEXT - KEEP LABEL",
    command=next_image,
    bg="#555555",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=18,
    pady=8
).grid(row=0, column=1, padx=8)

# ==========================================
# 16. CSV LOCATION
# ==========================================

save_location = tk.Label(
    root,
    text=f"Changes are saved automatically:\n{CSV_PATH}",
    font=("Arial", 9),
    bg="#202124",
    fg="#bbbbbb",
    wraplength=950
)

save_location.pack(pady=10)

# ==========================================
# 17. CLOSE APPLICATION
# ==========================================

def close_application():

    archive.close()
    root.destroy()

root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)

# ==========================================
# 18. START APPLICATION
# ==========================================

show_image()

root.mainloop()
