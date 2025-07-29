import cv2
import numpy as np
from skimage.filters import laplace
from skimage.measure import shannon_entropy
import urllib.request
import tempfile


def image_score(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    sharpness = laplace(gray).var()
    entropy = shannon_entropy(gray)
    # Combine scores with weights, should total to 1 (100%)
    return 0.4 * brightness + 0.3 * sharpness + 0.3 * entropy


def sort_image_urls_by_quality(image_urls: list[str]) -> list[str]:
    scored = []

    for url in image_urls:
        try:
            with urllib.request.urlopen(url) as response:
                with tempfile.NamedTemporaryFile(
                    delete=True, suffix=".jpg"
                ) as tmp_file:
                    tmp_file.write(response.read())
                    img = cv2.imread(tmp_file.name)
                    if img is not None:
                        score = image_score(img)
                        scored.append((url, score))
        except Exception as e:
            print(f"⚠️ Error processing {url}: {e}")

    # Sort by descending quality
    scored.sort(key=lambda x: x[1], reverse=True)
    return [url for url, _ in scored]
