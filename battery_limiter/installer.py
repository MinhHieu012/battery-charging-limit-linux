import os
import sys
import subprocess
from .utils import ensure_root

SERVICE_NAME = "battery-limit.service"
SERVICE_PATH = f"/etc/systemd/system/{SERVICE_NAME}"

SERVICE_TEMPLATE = """[Unit]
Description=Set Battery Charge Limit
After=multi-user.target

[Service]
Type=oneshot
ExecStart={python_exe} {script_path} --set {threshold}
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
"""

def install_service(threshold: int):
    """Create and enable a systemd service to set the threshold on boot."""
    ensure_root()
    
    # Get absolute paths
    python_exe = sys.executable
    script_path = os.path.abspath(sys.argv[0])
    
    if not os.path.exists(script_path):
        # Fallback if run as a module
        script_path = os.path.abspath(os.path.join(os.getcwd(), "main.py"))

    content = SERVICE_TEMPLATE.format(
        python_exe=python_exe,
        script_path=script_path,
        threshold=threshold
    )

    try:
        # Write service file
        with open(SERVICE_PATH, 'w') as f:
            f.write(content)
        
        # Reload, enable and start
        subprocess.run(["systemctl", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "enable", SERVICE_NAME], check=True)
        subprocess.run(["systemctl", "start", SERVICE_NAME], check=True)
        
        print(f"[*] Success: Service installed at {SERVICE_PATH}")
        print(f"[*] The battery limit of {threshold}% will be applied automatically on every boot.")
        
    except Exception as e:
        print(f"[!] Error installing service: {e}")

def uninstall_service():
    """Remove the systemd service."""
    ensure_root()
    
    if not os.path.exists(SERVICE_PATH):
        print("[-] Service not found.")
        return

    try:
        subprocess.run(["systemctl", "stop", SERVICE_NAME], check=False)
        subprocess.run(["systemctl", "disable", SERVICE_NAME], check=False)
        os.remove(SERVICE_PATH)
        subprocess.run(["systemctl", "daemon-reload"], check=True)
        print("[*] Service uninstalled successfully.")
    except Exception as e:
        print(f"[!] Error uninstalling service: {e}")
