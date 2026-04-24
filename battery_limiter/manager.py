import os
from typing import Optional, List

class BatteryManager:
    # Common sysfs paths for battery charging thresholds
    SYSFS_PATH = "/sys/class/power_supply"
    
    # Possible attribute names for stop threshold
    STOP_THRESHOLD_ATTRS = [
        "charge_control_end_threshold", 
        "charge_stop_threshold",
        "charge_control_limit_max",
        "charge_limit",
        "conservation_mode"  # Lenovo/IdeaPad toggle
    ]
    
    # Possible attribute names for start threshold
    START_THRESHOLD_ATTRS = [
        "charge_control_start_threshold", 
        "charge_start_threshold"
    ]

    # Additional platform driver paths for some laptops (e.g. Lenovo)
    PLATFORM_DRIVER_PATHS = [
        "/sys/bus/platform/drivers/ideapad_acpi",
        "/sys/devices/platform/ideapad_acpi",
        "/sys/devices/platform/ideapad"
    ]

    def __init__(self, battery_name: str = "BAT0"):
        self.battery_name = battery_name
        self.base_path = os.path.join(self.SYSFS_PATH, battery_name)

    @classmethod
    def discover_batteries(cls) -> List[str]:
        """List all available batteries in the system."""
        if not os.path.exists(cls.SYSFS_PATH):
            return []
        return [d for d in os.listdir(cls.SYSFS_PATH) if d.startswith("BAT")]

    def _get_attr_path(self, attrs: List[str]) -> Optional[str]:
        """Find the first existing attribute from a list of possible names."""
        # First check in the battery directory
        for attr in attrs:
            path = os.path.join(self.base_path, attr)
            if os.path.exists(path):
                return path
        
        # Fallback: search for any file containing 'threshold' in the battery directory
        if os.path.exists(self.base_path):
            for f in os.listdir(self.base_path):
                if "threshold" in f.lower():
                    # If we are looking for stop threshold, pick the most likely one
                    if "stop" in f.lower() or "end" in f.lower() or "limit" in f.lower():
                        return os.path.join(self.base_path, f)

        # Then check in platform driver paths (for conservation_mode)
        if "conservation_mode" in attrs:
            for base in self.PLATFORM_DRIVER_PATHS:
                if not os.path.exists(base):
                    continue
                # Search recursively for conservation_mode in this platform path
                for root, dirs, files in os.walk(base):
                    if "conservation_mode" in files:
                        return os.path.join(root, "conservation_mode")
        
        return None

    def get_stop_threshold_path(self) -> Optional[str]:
        return self._get_attr_path(self.STOP_THRESHOLD_ATTRS)

    def get_start_threshold_path(self) -> Optional[str]:
        return self._get_attr_path(self.START_THRESHOLD_ATTRS)

    def set_threshold(self, value: int, threshold_type: str = "stop") -> bool:
        """Set the charging threshold value (0-100)."""
        if not (0 <= value <= 100):
            raise ValueError("Threshold must be between 0 and 100.")

        path = self.get_stop_threshold_path() if threshold_type == "stop" else self.get_start_threshold_path()
        
        if not path:
            return False

        # Special handling for conservation_mode which is a toggle (0/1)
        if "conservation_mode" in path:
            # Usually 1 means "limit to 60/80%" and 0 means "full charge"
            write_value = "1" if value < 100 else "0"
        else:
            write_value = str(value)

        try:
            with open(path, 'w') as f:
                f.write(write_value)
            return True
        except Exception as e:
            print(f"Failed to write to {path}: {e}")
            return False

    def get_threshold(self, threshold_type: str = "stop") -> Optional[int]:
        """Read the current threshold value."""
        path = self.get_stop_threshold_path() if threshold_type == "stop" else self.get_start_threshold_path()
        
        if not path:
            return None

        try:
            with open(path, 'r') as f:
                return int(f.read().strip())
        except Exception:
            return None
