import cv2
import numpy as np
from skimage.filters import laplace
from skimage.measure import shannon_entropy
import os

# === Constants for magic numbers ===
COLORFULNESS_MEAN_WEIGHT = 0.3

BEIGE_HUE_MIN = 15
BEIGE_HUE_MAX = 45
BEIGE_PENALTY_WEIGHT = -0.5

BRIGHTNESS_WEIGHT = 0.15
SHARPNESS_WEIGHT = 0.15
ENTROPY_WEIGHT = 0.2
COLOR_WEIGHT = 0.3
SATURATION_WEIGHT = 0.15


def colorfulness(img):
    (B, G, R) = cv2.split(img.astype("float"))
    rg = np.abs(R - G)
    yb = np.abs(0.5 * (R + G) - B)

    std_rg = np.std(rg)
    std_yb = np.std(yb)
    mean_rg = np.mean(rg)
    mean_yb = np.mean(yb)

    return np.sqrt(std_rg**2 + std_yb**2) + COLORFULNESS_MEAN_WEIGHT * np.sqrt(
        mean_rg**2 + mean_yb**2
    )


def average_saturation(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return np.mean(hsv[:, :, 1])  # S channel


def beige_penalty(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hue = hsv[:, :, 0]
    # Penalize hues around BEIGE_HUE_MIN-BEIGE_HUE_MAX (typical beige/yellow range)
    mask = (hue > BEIGE_HUE_MIN) & (hue < BEIGE_HUE_MAX)
    beige_ratio = np.sum(mask) / hue.size
    return BEIGE_PENALTY_WEIGHT * beige_ratio  # negative score = penalty


def image_score(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    sharpness = laplace(gray).var()
    entropy = shannon_entropy(gray)
    color = colorfulness(img)
    saturation = average_saturation(img)
    penalty = beige_penalty(img)

    return (
        BRIGHTNESS_WEIGHT * brightness
        + SHARPNESS_WEIGHT * sharpness
        + ENTROPY_WEIGHT * entropy
        + COLOR_WEIGHT * color
        + SATURATION_WEIGHT * saturation
        + penalty
    )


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
