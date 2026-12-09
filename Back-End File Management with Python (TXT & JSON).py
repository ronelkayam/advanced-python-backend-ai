import json

def save_server_config(config_data: dict):
    try:
        with open("settings.json", "w", encoding="utf-8") as file:
            json.dump(config_data, file, indent=4, ensure_ascii=False)
        print("Configuration saved successfully.")
    except Exception as e:
        print(f"Error saving configuration: {e}")


def load_server_config() -> dict:
    default_config = {"host": "127.0.0.1", "port": 5000, "debug": True}
    try:
        with open("settings.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print("Configuration file not found. Returning default configuration.")
        return default_config
    except Exception as e:
        print(f"Error loading configuration: {e}")
        return default_config


def log_event(message: str):
    try:
        #Change to the correct filename and "a" (append) mode.
        with open("server_activity.log", "a", encoding="utf-8") as file:
            file.write(message + "\n")
    except Exception as e:
        print(f"Error logging event: {e}")


def print_log():
    try:
        #Change to the correct filename
        with open("server_activity.log", "r", encoding="utf-8") as file:
            lines = file.readlines()
            for index, line in enumerate(lines, start=1):
                print(f"{index}. {line.strip()}")
    except FileNotFoundError:
        print("Log file does not exist yet.")
    except Exception as e:
        print(f"Error reading log file: {e}")

# Main Program
if __name__ == "__main__":
    # 1. Save initial configuration
    initial_config = {"host": "192.168.1.10", "port": 8080, "debug": False}
    save_server_config(initial_config)

    # 2. Log server events
    log_event("Server initialized successfully.")
    log_event("Connected to database at 192.168.1.10.")
    log_event("Warning: High memory usage detected.")

    # 3. Load and display current configuration
    current_config = load_server_config()
    print("\nCurrent Configuration:", current_config)

    # 4. Display logs
    print("\n--- Server Logs ---")
    print_log()  #Call to the log printing function


