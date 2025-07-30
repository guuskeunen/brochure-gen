import cv2
import numpy as np
from skimage.filters import laplace
from skimage.measure import shannon_entropy
import os


def image_score(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    sharpness = laplace(gray).var()
    entropy = shannon_entropy(gray)
    # Combine scores with weights, should total to 1 (100%)
    return 0.4 * brightness + 0.3 * sharpness + 0.3 * entropy


def sort_image_paths_by_quality(image_paths: list[str]) -> list[str]:
    scored = []

    for path in image_paths:
        try:
            if not os.path.exists(path):
                continue
            img = cv2.imread(path)
            if img is not None:
                score = image_score(img)
                scored.append((path, score))
        except Exception as e:
            print(f"⚠️ Error processing {path}: {e}")

    # Sort by descending quality
    scored.sort(key=lambda x: x[1], reverse=True)
    return [path for path, _ in scored]
