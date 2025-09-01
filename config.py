"""
Configuration file for Smart Stethoscope Application
Centralized settings for easy customization
"""

import os
from pathlib import Path

# =============================================================================
# PATHS AND DIRECTORIES
# =============================================================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()

# Model files
MODEL_PATH = PROJECT_ROOT / "yamnet_transfer_model.keras"
YAMNET_HUB_URL = "https://tfhub.dev/google/yamnet/1"

# Data directories
RECEIVED_AUDIO_DIR = PROJECT_ROOT / "received_audio"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Ensure directories exist
for directory in [RECEIVED_AUDIO_DIR, LOGS_DIR, REPORTS_DIR]:
    directory.mkdir(exist_ok=True)

# =============================================================================
# AUDIO SETTINGS
# =============================================================================

# Audio processing parameters
SAMPLE_RATE = 16000  # Hz - Must match ESP32 setting
AUDIO_CHANNELS = 1   # Mono
AUDIO_BITS = 16      # 16-bit audio
RECORD_DURATION = 5  # seconds - Default recording length

# Supported audio formats
SUPPORTED_AUDIO_FORMATS = [".wav", ".mp3", ".flac", ".m4a"]

# Audio quality settings
MIN_AUDIO_DURATION = 1.0    # Minimum duration in seconds
MAX_AUDIO_DURATION = 30.0   # Maximum duration in seconds
NORMALIZE_AUDIO = True      # Normalize audio amplitude

# =============================================================================
# BLUETOOTH SETTINGS
# =============================================================================

# ESP32 Bluetooth configuration
ESP32_DEVICE_NAME = "SmartStethoscope"
ESP32_PIN = "1234"
BLUETOOTH_CHANNEL = 1  # RFCOMM channel
BLUETOOTH_TIMEOUT = 30  # Connection timeout in seconds

# File transfer settings
TRANSFER_CHUNK_SIZE = 512  # bytes
TRANSFER_PROGRESS_INTERVAL = 4096  # Show progress every N bytes

# =============================================================================
# MACHINE LEARNING SETTINGS
# =============================================================================

# Disease classification classes
CLASS_NAMES = [
    "Bronchial",
    "Asthma", 
    "COPD",
    "Healthy",
    "Pneumonia"
]

# Model prediction settings
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for reliable prediction
PREDICTION_BATCH_SIZE = 32  # Batch size for model predictions

# YAMNet settings
YAMNET_SAMPLE_RATE = 16000
YAMNET_HOP_LENGTH = 512

# =============================================================================
# WEB APPLICATION SETTINGS
# =============================================================================

# Streamlit configuration
APP_TITLE = "Smart Stethoscope - Lung Disease Detection"
APP_ICON = "🫁"
PAGE_LAYOUT = "wide"
SIDEBAR_STATE = "expanded"

# UI Theme colors
PRIMARY_COLOR = "#1f77b4"
SECONDARY_COLOR = "#ff7f0e"
SUCCESS_COLOR = "#2ca02c"
WARNING_COLOR = "#ff7f0e"
ERROR_COLOR = "#d62728"

# Chart settings
CHART_HEIGHT = 400
CHART_WIDTH = 600

# =============================================================================
# LOGGING SETTINGS
# =============================================================================

# Log file configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "smart_stethoscope.log"
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# =============================================================================
# HARDWARE SETTINGS
# =============================================================================

# ESP32 GPIO pins (for reference)
ESP32_I2S_PINS = {
    "WS": 15,    # Word select
    "SCK": 14,   # Serial clock
    "SD": 32,    # Serial data
}

# I2S Configuration
I2S_BUFFER_SIZE = 1024
I2S_DMA_BUF_COUNT = 8
I2S_DMA_BUF_LEN = 1024

# =============================================================================
# ANALYSIS SETTINGS
# =============================================================================

# Audio analysis parameters
FEATURE_EXTRACTION_OVERLAP = 0.5  # Overlap between analysis windows
MIN_SIGNAL_AMPLITUDE = 0.01       # Minimum signal level to consider valid

# Visualization settings
SPECTROGRAM_N_FFT = 2048
SPECTROGRAM_HOP_LENGTH = 512
SPECTROGRAM_N_MELS = 128

# =============================================================================
# EXPORT SETTINGS
# =============================================================================

# Report generation
REPORT_FORMAT = "markdown"  # markdown, html, pdf
INCLUDE_VISUALIZATIONS = True
INCLUDE_RAW_DATA = False

# Data export formats
EXPORT_FORMATS = {
    "csv": "text/csv",
    "json": "application/json",
    "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
}

# =============================================================================
# SECURITY SETTINGS
# =============================================================================

# File upload restrictions
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_EXTENSIONS = [".wav", ".mp3", ".flac"]

# Bluetooth security
REQUIRE_PAIRING = True
ENCRYPTION_ENABLED = True

# =============================================================================
# PERFORMANCE SETTINGS
# =============================================================================

# Memory management
MAX_CONCURRENT_ANALYSES = 3
CACHE_SIZE = 100  # Number of recent analyses to cache

# Processing optimization
USE_MULTIPROCESSING = True
MAX_WORKERS = 4  # Number of worker processes

# =============================================================================
# DEVELOPMENT SETTINGS
# =============================================================================

# Debug mode
DEBUG_MODE = os.getenv("DEBUG", "False").lower() == "true"
VERBOSE_LOGGING = DEBUG_MODE

# Testing
TEST_DATA_DIR = PROJECT_ROOT / "test_data"
GENERATE_TEST_REPORTS = DEBUG_MODE

# =============================================================================
# MEDICAL DISCLAIMER
# =============================================================================

MEDICAL_DISCLAIMER = """
⚠️ MEDICAL DISCLAIMER:
This Smart Stethoscope system is intended for educational and research purposes only. 
It is NOT a medical device and should NOT be used for actual medical diagnosis or treatment.

The AI predictions are based on machine learning models that may have limitations and biases.
Always consult qualified healthcare professionals for any medical decisions or concerns.

The developers and contributors to this project are not responsible for any medical 
decisions made based on the output of this system.
"""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_model_path():
    """Get the path to the trained model file"""
    return MODEL_PATH if MODEL_PATH.exists() else None

def get_audio_save_path(filename=None):
    """Get path for saving audio files"""
    if filename is None:
        from datetime import datetime
        filename = f"recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
    return RECEIVED_AUDIO_DIR / filename

def get_log_path():
    """Get path for log files"""
    return LOG_FILE

def is_valid_audio_file(file_path):
    """Check if file is a valid audio file"""
    return Path(file_path).suffix.lower() in SUPPORTED_AUDIO_FORMATS

def get_class_color(class_name):
    """Get color for disease class visualization"""
    colors = {
        "Healthy": SUCCESS_COLOR,
        "Bronchial": WARNING_COLOR,
        "Asthma": WARNING_COLOR,
        "COPD": ERROR_COLOR,
        "Pneumonia": ERROR_COLOR
    }
    return colors.get(class_name, PRIMARY_COLOR)

# =============================================================================
# VALIDATION
# =============================================================================

def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check required directories
    if not PROJECT_ROOT.exists():
        errors.append(f"Project root directory not found: {PROJECT_ROOT}")
    
    # Check audio settings
    if SAMPLE_RATE <= 0:
        errors.append("Sample rate must be positive")
    
    if RECORD_DURATION <= 0:
        errors.append("Record duration must be positive")
    
    # Check class names
    if len(CLASS_NAMES) == 0:
        errors.append("At least one class name must be defined")
    
    # Check file sizes
    if MAX_FILE_SIZE <= 0:
        errors.append("Maximum file size must be positive")
    
    if errors:
        raise ValueError(f"Configuration errors found:\n" + "\n".join(f"- {error}" for error in errors))
    
    return True

# Validate configuration on import
if __name__ != "__main__":
    validate_config()

# =============================================================================
# CONFIGURATION SUMMARY
# =============================================================================

if __name__ == "__main__":
    print("🔧 Smart Stethoscope Configuration")
    print("=" * 50)
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Model Path: {MODEL_PATH}")
    print(f"Audio Settings: {SAMPLE_RATE}Hz, {AUDIO_CHANNELS} channel(s), {AUDIO_BITS}-bit")
    print(f"Classes: {', '.join(CLASS_NAMES)}")
    print(f"Bluetooth Device: {ESP32_DEVICE_NAME}")
    print(f"Debug Mode: {DEBUG_MODE}")
    print("=" * 50)
    
    try:
        validate_config()
        print("✅ Configuration is valid")
    except ValueError as e:
        print(f"❌ Configuration errors:\n{e}")



