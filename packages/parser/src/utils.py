"""
Utilities: logging, folder management, identifier normalization.
"""

import os
import shutil
import logging
from logging.handlers import RotatingFileHandler


# ---------------------------------------
# LOGGING
# ---------------------------------------

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("ParserLogger")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = RotatingFileHandler("logs/parser.log", maxBytes=5_000_000, backupCount=5)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)


# ---------------------------------------
# NORMALIZATION
# ---------------------------------------

def normalize_identifier(name):
    if not name:
        return None
    return name.replace('"', "").replace("'", "").lower()


# ---------------------------------------
# FOLDER CLEANUP
# ---------------------------------------

def ensure_clean_directory(path):
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path, exist_ok=True)
