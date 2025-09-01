"""
Phone File Sender Simulator
This script simulates sending files from Android phone to ESP32
Use this to test your ESP32 before using your actual phone
"""

import serial
import time
import os

class ESP32FileSender:
    def __init__(self, port="COM3", baudrate=115200):
        """Initialize ESP32 communication"""
        self.port = port
        self.baudrate = baudrate
        self.connection = None
        
    def connect(self):
        """Connect to ESP32 via USB Serial"""
        try:
            print(f"🔌 Connecting to ESP32 on {self.port}...")
            self.connection = serial.Serial(self.port, self.baudrate, timeout=5)
            time.sleep(2)  # Wait for ESP32 to initialize
            print("✅ Connected to ESP32!")
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print("💡 Try different COM ports: COM1, COM3, COM4, COM5, etc.")
            return False
    
    def send_command(self, command):
        """Send command to ESP32"""
        if not self.connection:
            print("❌ Not connected to ESP32")
            return None
        
        try:
            print(f"📤 Sending: {command}")
            self.connection.write((command + "\n").encode())
            
            # Wait for response
            response_lines = []
            start_time = time.time()
            
            while time.time() - start_time < 5:  # 5 second timeout
                if self.connection.in_waiting > 0:
                    line = self.connection.readline().decode().strip()
                    if line:
                        response_lines.append(line)
                        print(f"📥 ESP32: {line}")
                        
                        # Check for completion indicators
                        if "✅" in line or "❌" in line or "RESULT:" in line:
                            break
                time.sleep(0.1)
            
            return response_lines
        except Exception as e:
            print(f"❌ Communication error: {e}")
            return None
    
    def send_file(self, file_path):
        """Send file to ESP32 (simulates Bluetooth transfer)"""
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return False
        
        filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        
        print(f"📁 Sending file: {filename} ({file_size} bytes)")
        
        # Step 1: Send upload command
        response = self.send_command(f"UPLOAD:{filename}")
        if not response or "READY_FOR_FILE" not in str(response):
            print("❌ ESP32 not ready for file")
            return False
        
        # Step 2: Send file size
        print(f"📊 Sending file size: {file_size}")
        self.connection.write(f"{file_size}\n".encode())
        
        # Wait for SIZE_OK
        response = self.connection.readline().decode().strip()
        print(f"📥 ESP32: {response}")
        if "SIZE_OK" not in response:
            print("❌ ESP32 rejected file size")
            return False
        
        # Wait for SEND_DATA
        response = self.connection.readline().decode().strip()
        print(f"📥 ESP32: {response}")
        if "SEND_DATA" not in response:
            print("❌ ESP32 not ready for data")
            return False
        
        # Step 3: Send file data
        print("📤 Sending file data...")
        with open(file_path, 'rb') as f:
            sent_bytes = 0
            while True:
                chunk = f.read(100)  # Send in small chunks
                if not chunk:
                    break
                
                self.connection.write(chunk)
                sent_bytes += len(chunk)
                
                # Show progress
                progress = (sent_bytes * 100) // file_size
                if sent_bytes % 1000 == 0 or sent_bytes == file_size:
                    print(f"📈 Progress: {progress}% ({sent_bytes}/{file_size})")
                
                time.sleep(0.01)  # Small delay to prevent overflow
        
        print("✅ File sent successfully!")
        
        # Wait for ESP32 responses
        print("⏳ Waiting for ESP32 processing...")
        start_time = time.time()
        
        while time.time() - start_time < 30:  # 30 second timeout
            if self.connection.in_waiting > 0:
                line = self.connection.readline().decode().strip()
                if line:
                    print(f"📥 ESP32: {line}")
                    
                    if "RESULT:" in line:
                        print("🎯 AI Analysis Complete!")
                        break
            time.sleep(0.1)
        
        return True
    
    def test_connection(self):
        """Test ESP32 connection"""
        print("🧪 Testing ESP32 connection...")
        response = self.send_command("TEST")
        if response and "ESP32 Connected" in str(response):
            print("✅ ESP32 test successful!")
            return True
        else:
            print("❌ ESP32 test failed!")
            return False
    
    def get_status(self):
        """Get ESP32 status"""
        print("📊 Getting ESP32 status...")
        self.send_command("STATUS")
    
    def disconnect(self):
        """Disconnect from ESP32"""
        if self.connection:
            self.connection.close()
            print("🔌 Disconnected from ESP32")

def find_esp32_port():
    """Try to find ESP32 automatically"""
    import serial.tools.list_ports
    
    print("🔍 Scanning for ESP32...")
    ports = serial.tools.list_ports.comports()
    
    for port in ports:
        print(f"   Found: {port.device} - {port.description}")
        if "USB" in port.description or "Serial" in port.description:
            return port.device
    
    return None

def main():
    print("🫁 Smart Stethoscope - ESP32 File Sender")
    print("=" * 50)
    
    # Try to find ESP32 automatically
    esp32_port = find_esp32_port()
    
    if not esp32_port:
        esp32_port = input("Enter ESP32 COM port (e.g., COM3): ").strip()
    
    # Create sender instance
    sender = ESP32FileSender(esp32_port)
    
    # Connect to ESP32
    if not sender.connect():
        print("\n💡 Troubleshooting:")
        print("1. Make sure ESP32 is connected via USB")
        print("2. Check Device Manager for correct COM port")
        print("3. Make sure ESP32 code is uploaded and running")
        print("4. Try different COM ports (COM1, COM3, COM4, etc.)")
        return
    
    try:
        while True:
            print("\n" + "=" * 50)
            print("📋 Options:")
            print("1. Test ESP32 connection")
            print("2. Get ESP32 status")
            print("3. Send audio file")
            print("4. Send sample file (esp32_audio.wav)")
            print("5. Quit")
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == "1":
                sender.test_connection()
                
            elif choice == "2":
                sender.get_status()
                
            elif choice == "3":
                file_path = input("Enter file path: ").strip()
                sender.send_file(file_path)
                
            elif choice == "4":
                if os.path.exists("esp32_audio.wav"):
                    sender.send_file("esp32_audio.wav")
                else:
                    print("❌ esp32_audio.wav not found in current directory")
                
            elif choice == "5":
                break
                
            else:
                print("❌ Invalid option")
    
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    
    finally:
        sender.disconnect()

if __name__ == "__main__":
    main()



