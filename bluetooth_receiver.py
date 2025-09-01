"""
Bluetooth Receiver for Smart Stethoscope ESP32
Receives WAV files from ESP32 via Bluetooth SPP (Serial Port Profile)
"""

import bluetooth
import os
import time
import threading
import queue
import struct
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bluetooth_receiver.log'),
        logging.StreamHandler()
    ]
)

class BluetoothReceiver:
    def __init__(self, device_name="SmartStethoscope", save_directory="received_audio"):
        self.device_name = device_name
        self.save_directory = save_directory
        self.socket = None
        self.connected = False
        self.receiving_file = False
        self.file_queue = queue.Queue()
        
        # Create save directory if it doesn't exist
        os.makedirs(save_directory, exist_ok=True)
        
        logging.info(f"Bluetooth Receiver initialized. Save directory: {save_directory}")
    
    def scan_devices(self, duration=10):
        """Scan for available Bluetooth devices"""
        logging.info(f"Scanning for Bluetooth devices for {duration} seconds...")
        try:
            devices = bluetooth.discover_devices(duration=duration, lookup_names=True)
            logging.info(f"Found {len(devices)} devices:")
            
            target_device = None
            for addr, name in devices:
                logging.info(f"  {name} - {addr}")
                if name == self.device_name:
                    target_device = (addr, name)
                    logging.info(f"  >>> Found target device: {self.device_name}")
            
            return devices, target_device
        except Exception as e:
            logging.error(f"Error during device scan: {e}")
            return [], None
    
    def connect_to_device(self, device_addr=None):
        """Connect to ESP32 device"""
        try:
            if device_addr is None:
                # Scan for the device first
                _, target = self.scan_devices()
                if target is None:
                    logging.error(f"Device '{self.device_name}' not found")
                    return False
                device_addr = target[0]
            
            logging.info(f"Connecting to {device_addr}...")
            
            # Create Bluetooth socket
            self.socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.socket.connect((device_addr, 1))  # Channel 1 for SPP
            
            self.connected = True
            logging.info("Successfully connected to ESP32!")
            return True
            
        except Exception as e:
            logging.error(f"Connection failed: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Disconnect from device"""
        if self.socket:
            try:
                self.socket.close()
                logging.info("Disconnected from device")
            except:
                pass
        self.connected = False
        self.socket = None
    
    def send_command(self, command):
        """Send command to ESP32"""
        if not self.connected or not self.socket:
            logging.error("Not connected to device")
            return False
        
        try:
            self.socket.send(command.encode())
            logging.info(f"Sent command: {command}")
            return True
        except Exception as e:
            logging.error(f"Error sending command: {e}")
            return False
    
    def receive_file(self):
        """Receive WAV file from ESP32"""
        if not self.connected or not self.socket:
            logging.error("Not connected to device")
            return None
        
        try:
            # Wait for file size information
            size_data = ""
            while True:
                data = self.socket.recv(1).decode()
                if data == '\n':
                    break
                size_data += data
            
            if not size_data.startswith("FILE_SIZE:"):
                logging.error(f"Invalid file size format: {size_data}")
                return None
            
            file_size = int(size_data.split(":")[1])
            logging.info(f"Expecting file of size: {file_size} bytes")
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"recording_{timestamp}.wav"
            filepath = os.path.join(self.save_directory, filename)
            
            # Receive file data
            received_bytes = 0
            with open(filepath, 'wb') as f:
                while received_bytes < file_size:
                    chunk_size = min(1024, file_size - received_bytes)
                    chunk = self.socket.recv(chunk_size)
                    if not chunk:
                        break
                    
                    f.write(chunk)
                    received_bytes += len(chunk)
                    
                    # Progress indicator
                    progress = (received_bytes / file_size) * 100
                    if received_bytes % 4096 == 0:  # Update every 4KB
                        logging.info(f"Receiving: {progress:.1f}% ({received_bytes}/{file_size} bytes)")
            
            # Wait for end marker
            end_marker = ""
            while True:
                data = self.socket.recv(1).decode()
                if data == '\n':
                    break
                end_marker += data
            
            if end_marker == "FILE_END":
                logging.info(f"File received successfully: {filepath}")
                return filepath
            else:
                logging.error(f"Invalid end marker: {end_marker}")
                return None
                
        except Exception as e:
            logging.error(f"Error receiving file: {e}")
            return None
    
    def listen_for_files(self):
        """Continuously listen for incoming files"""
        logging.info("Starting to listen for files...")
        
        while self.connected:
            try:
                # Check if there's incoming data
                self.socket.settimeout(1.0)  # 1 second timeout
                data = self.socket.recv(1024).decode()
                
                if "FILE_SIZE:" in data:
                    # File transmission starting
                    logging.info("File transmission detected")
                    filepath = self.receive_file()
                    if filepath:
                        self.file_queue.put(filepath)
                elif data:
                    # Regular status message
                    logging.info(f"ESP32: {data.strip()}")
                    
            except bluetooth.BluetoothError as e:
                if "timed out" not in str(e):
                    logging.error(f"Bluetooth error: {e}")
                    break
            except Exception as e:
                logging.error(f"Error in listening loop: {e}")
                break
        
        logging.info("Stopped listening for files")
    
    def get_received_files(self):
        """Get list of received files"""
        files = []
        while not self.file_queue.empty():
            files.append(self.file_queue.get())
        return files
    
    def interactive_mode(self):
        """Interactive command-line interface"""
        print("\n=== Smart Stethoscope Bluetooth Receiver ===")
        print("Commands:")
        print("  scan    - Scan for devices")
        print("  connect - Connect to ESP32")
        print("  record  - Start recording (send 'R')")
        print("  stop    - Stop recording (send 'S')")
        print("  transmit- Request file transmission (send 'T')")
        print("  list    - List files on ESP32 (send 'L')")
        print("  listen  - Start listening for files")
        print("  files   - Show received files")
        print("  quit    - Exit")
        print()
        
        listening_thread = None
        
        while True:
            try:
                command = input("BT> ").strip().lower()
                
                if command == "quit":
                    break
                elif command == "scan":
                    self.scan_devices()
                elif command == "connect":
                    self.connect_to_device()
                elif command == "record":
                    self.send_command("R")
                elif command == "stop":
                    self.send_command("S")
                elif command == "transmit":
                    self.send_command("T")
                elif command == "list":
                    self.send_command("L")
                elif command == "listen":
                    if self.connected and (listening_thread is None or not listening_thread.is_alive()):
                        listening_thread = threading.Thread(target=self.listen_for_files)
                        listening_thread.daemon = True
                        listening_thread.start()
                        print("Started listening for files...")
                    else:
                        print("Not connected or already listening")
                elif command == "files":
                    files = self.get_received_files()
                    if files:
                        print("Received files:")
                        for f in files:
                            print(f"  {f}")
                    else:
                        print("No files received")
                elif command == "":
                    continue
                else:
                    print(f"Unknown command: {command}")
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                logging.error(f"Error in interactive mode: {e}")
        
        # Cleanup
        if listening_thread and listening_thread.is_alive():
            print("Stopping listener...")
        self.disconnect()


def main():
    """Main function for standalone execution"""
    receiver = BluetoothReceiver()
    
    try:
        receiver.interactive_mode()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        receiver.disconnect()


if __name__ == "__main__":
    main()