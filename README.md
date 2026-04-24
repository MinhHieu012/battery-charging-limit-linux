# Linux Battery Charging Limit Utility

A simple Python utility to manage battery charging thresholds on Linux laptops. This tool helps prolong battery life by preventing it from being fully charged to 100%.

## Prerequisites
- Linux Kernel with battery threshold support (ASUS, ThinkPad, Dell, etc.)
- Python 3.x
- Root privileges (sudo) for applying changes.

## Project Structure
```text
battery-charging-limit/
├── battery_limiter/    # Core package
│   ├── manager.py      # Hardware interaction logic
│   ├── cli.py          # CLI command handling
│   ├── installer.py    # Systemd automation logic (New!)
│   └── utils.py        # Utility functions
├── main.py             # Entry point
└── README.md
```

## Usage

### 1. Basic Commands
- **List available batteries:**
  ```bash
  python3 main.py --list
  ```
- **Get current thresholds:**
  ```bash
  python3 main.py --get
  ```
- **Set stop threshold temporarily (80%):**
  ```bash
  sudo python3 main.py --set 80
  ```

### 2. Automation (Persistent after Reboot)
By default, Linux resets battery thresholds after a reboot. Use the built-in installer to make your settings permanent.

- **Automatically apply 80% limit on every boot:**
  ```bash
  sudo python3 main.py --install 80
  ```
  *This command creates, enables, and starts a systemd service for you.*

- **Remove the automatic limit:**
  ```bash
  sudo python3 main.py --uninstall
  ```

## Supported Hardware
This tool automatically detects the correct sysfs attributes for:
- **ASUS:** `charge_control_end_threshold`
- **ThinkPad/Lenovo:** `charge_control_start_threshold`, `charge_control_end_threshold`
- **Dell:** New kernel support for `charge_control_end_threshold`
- Other laptops using standard ACPI battery drivers.

## How it Works
The utility writes to the `/sys/class/power_supply/BAT*/` interface provided by the Linux kernel. It abstracts the differences between various laptop manufacturers to provide a consistent interface.
