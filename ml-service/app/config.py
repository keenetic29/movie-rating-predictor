import os
from pathlib import Path

import torch

BASE_DIR = Path(__file__).resolve().parent.parent

ARTIFACTS_DIR = BASE_DIR / "artifacts"
PREPROCESSORS_DIR = ARTIFACTS_DIR / "preprocessors"
MODELS_DIR = ARTIFACTS_DIR / "models"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# Будет использовано при загрузке