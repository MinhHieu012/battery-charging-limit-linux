import argparse
from .manager import BatteryManager
from .utils import ensure_root
from .installer import install_service, uninstall_service

def main():
    parser = argparse.ArgumentParser(description="Linux Battery Charging Limit Utility")
    parser.add_argument("-b", "--battery", default="BAT0", help="Battery name (default: BAT0)")
    parser.add_argument("-s", "--set", type=int, help="Set the stop charging threshold (0-100)")
    parser.add_argument("--start", type=int, help="Set the start charging threshold (if supported)")
    parser.add_argument("-g", "--get", action="store_true", help="Get current thresholds")
    parser.add_argument("-l", "--list", action="store_true", help="List available batteries")
    parser.add_argument("--install", type=int, metavar="THRESHOLD", help="Install systemd service to apply threshold on boot")
    parser.add_argument("--uninstall", action="store_true", help="Remove the systemd service")

    args = parser.parse_args()
    
    if args.install is not None:
        install_service(args.install)
        return

    if args.uninstall:
        uninstall_service()
        return

    manager = BatteryManager(args.battery)

    if args.list:
        batteries = BatteryManager.discover_batteries()
        print(f"Available batteries: {', '.join(batteries) if batteries else 'None found'}")
        return

    if args.get:
        stop = manager.get_threshold("stop")
        start = manager.get_threshold("start")
        stop_path = manager.get_stop_threshold_path()
        start_path = manager.get_start_threshold_path()
        
        print(f"Battery: {args.battery}")
        print(f"  Stop Threshold: {stop if stop is not None else 'Not Supported'}")
        if stop_path:
            print(f"    (Path: {stop_path})")
        print(f"  Start Threshold: {start if start is not None else 'Not Supported'}")
        if start_path:
            print(f"    (Path: {start_path})")
        return

    if args.set is not None or args.start is not None:
        ensure_root()
        
        if args.set is not None:
            if manager.set_threshold(args.set, "stop"):
                path = manager.get_stop_threshold_path()
                print(f"Successfully set stop threshold to {args.set}% for {args.battery}")
                if "conservation_mode" in path:
                    print(f"  (Using Lenovo Conservation Mode: {path})")
                else:
                    print(f"  (Path: {path})")
            else:
                print(f"Error: Stop threshold not supported for {args.battery}")
                print("  Note: This could be because your hardware/driver doesn't support it.")

        if args.start is not None:
            if manager.set_threshold(args.start, "start"):
                path = manager.get_start_threshold_path()
                print(f"Successfully set start threshold to {args.start}% for {args.battery}")
                print(f"  (Path: {path})")
            else:
                print(f"Error: Start threshold not supported for {args.battery}")
        return

    parser.print_help()

if __name__ == "__main__":
    main()
