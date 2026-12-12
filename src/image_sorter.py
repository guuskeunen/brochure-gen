"""Rank listing photos so the most striking one becomes the hero."""

from functools import lru_cache

import cv2
import numpy as np
from skimage.filters import laplace
from skimage.measure import shannon_entropy

from src.image_utils import load_image_bytes

COLORFULNESS_MEAN_WEIGHT = 0.3

BEIGE_HUE_MIN = 15
BEIGE_HUE_MAX = 45
BEIGE_PENALTY_WEIGHT = -0.5

BRIGHTNESS_WEIGHT = 0.15
SHARPNESS_WEIGHT = 0.15
ENTROPY_WEIGHT = 0.2
COLOR_WEIGHT = 0.3
SATURATION_WEIGHT = 0.15

ANALYSIS_WIDTH = 640  # score on a downscaled copy: faster and scale independent


def colorfulness(img):
    (B, G, R) = cv2.split(img.astype("float"))
    rg = np.abs(R - G)
    yb = np.abs(0.5 * (R + G) - B)
    return np.sqrt(np.std(rg) ** 2 + np.std(yb) ** 2) + COLORFULNESS_MEAN_WEIGHT * np.sqrt(
        np.mean(rg) ** 2 + np.mean(yb) ** 2
    )


def average_saturation(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return np.mean(hsv[:, :, 1])


def beige_penalty(img):
    hue = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 0]
    mask = (hue > BEIGE_HUE_MIN) & (hue < BEIGE_HUE_MAX)
    return BEIGE_PENALTY_WEIGHT * (np.sum(mask) / hue.size)


def image_score(img) -> float:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return float(
        BRIGHTNESS_WEIGHT * np.mean(gray)
        + SHARPNESS_WEIGHT * laplace(gray).var()
        + ENTROPY_WEIGHT * shannon_entropy(gray)
        + COLOR_WEIGHT * colorfulness(img)
        + SATURATION_WEIGHT * average_saturation(img)
        + beige_penalty(img)
    )


@lru_cache(maxsize=512)
def score_image_source(src: str) -> float:
    raw = load_image_bytes(src)
    if not raw:
        return float("-inf")
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return float("-inf")
    if img.shape[1] > ANALYSIS_WIDTH:
        scale = ANALYSIS_WIDTH / img.shape[1]
        img = cv2.resize(img, (ANALYSIS_WIDTH, int(img.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    return image_score(img)


def sort_images_by_quality(sources: list[str]) -> list[str]:
    """Best first. Unreadable images are dropped."""
    scored = [(src, score_image_source(src)) for src in sources]
    scored = [s for s in scored if s[1] != float("-inf")]
    scored.sort(key=lambda s: s[1], reverse=True)
    return [src for src, _ in scored]
