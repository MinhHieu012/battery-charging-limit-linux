import os
import sys

def is_root():
    """Check if the script is running with root privileges."""
    return os.getuid() == 0

def ensure_root():
    """Exit if not running as root."""
    if not is_root():
        print("Error: This operation requires root privileges. Please run with 'sudo'.")
        sys.exit(1)
