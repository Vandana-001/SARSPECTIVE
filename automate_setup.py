"""
Smart Stethoscope Automation Script
This script helps you set up and test your complete system automatically
"""

import os
import subprocess
import time
import requests
import webbrowser
from pathlib import Path

class SmartStethoscopeAutomator:
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.flask_process = None
        
    def print_header(self):
        print("🫁 Smart Stethoscope - Automation Setup")
        print("=" * 60)
        print("This script will help you set up your complete system!")
        print("=" * 60)
    
    def check_flask_server(self):
        """Check if Flask server is running"""
        try:
            response = requests.get("http://localhost:5000/health", timeout=3)
            if response.status_code == 200:
                print("✅ Flask server is running")
                return True
        except:
            pass
        print("❌ Flask server is not running")
        return False
    
    def start_flask_server(self):
        """Start Flask server if not running"""
        if self.check_flask_server():
            return True
        
        print("🚀 Starting Flask server...")
        try:
            # Start server in background
            self.flask_process = subprocess.Popen([
                "python", "simple_flask_server.py"
            ], cwd=self.project_dir)
            
            # Wait for server to start
            for i in range(10):
                time.sleep(1)
                if self.check_flask_server():
                    print("✅ Flask server started successfully!")
                    return True
                print(f"   Waiting... ({i+1}/10)")
            
            print("❌ Flask server failed to start")
            return False
        except Exception as e:
            print(f"❌ Error starting Flask server: {e}")
            return False
    
    def show_esp32_config(self):
        """Show ESP32 configuration instructions"""
        print("\n📱 ESP32 Configuration Instructions")
        print("-" * 40)
        
        # Get local IP
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except:
            local_ip = "YOUR_IP_ADDRESS"
        
        print(f"1. Open Arduino IDE")
        print(f"2. Open file: esp32_simple.ino")
        print(f"3. Update these lines:")
        print(f"   - Line 30: const char* WIFI_SSID = \"YOUR_WIFI_NAME\";")
        print(f"   - Line 31: const char* WIFI_PASSWORD = \"YOUR_WIFI_PASSWORD\";")
        print(f"   - Line 34: const char* SERVER_URL = \"http://{local_ip}:5000/predict\";")
        print(f"4. Connect ESP32 via USB")
        print(f"5. Select correct board and port in Arduino IDE")
        print(f"6. Upload the code")
        print(f"\n📡 Your computer's IP: {local_ip}")
        print(f"🌐 Server URL: http://{local_ip}:5000")
    
    def test_system(self):
        """Test the complete system"""
        print("\n🧪 System Testing")
        print("-" * 40)
        
        # Test Flask server
        if self.check_flask_server():
            print("✅ Flask server: OK")
            
            # Test prediction endpoint
            if os.path.exists("esp32_audio.wav"):
                try:
                    with open("esp32_audio.wav", "rb") as f:
                        response = requests.post(
                            "http://localhost:5000/predict",
                            files={"audio": f},
                            timeout=10
                        )
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ ML Prediction: {result.get('prediction')} ({result.get('confidence', 0)*100:.1f}%)")
                    else:
                        print("❌ Prediction test failed")
                except Exception as e:
                    print(f"❌ Prediction test error: {e}")
            else:
                print("⚠️  No test audio file found")
        else:
            print("❌ Flask server: FAIL")
        
        # Check if ESP32 file exists
        if os.path.exists("esp32_simple.ino"):
            print("✅ ESP32 code: Ready")
        else:
            print("❌ ESP32 code: Missing")
        
        # Check Python file sender
        if os.path.exists("phone_file_sender.py"):
            print("✅ File sender script: Ready")
        else:
            print("❌ File sender script: Missing")
    
    def run_esp32_tester(self):
        """Run ESP32 testing script"""
        print("\n🔌 ESP32 Testing")
        print("-" * 40)
        print("This will help you test file transfer to ESP32")
        
        response = input("Do you want to run ESP32 file sender? (y/n): ").lower()
        if response == 'y':
            try:
                subprocess.run(["python", "phone_file_sender.py"], cwd=self.project_dir)
            except Exception as e:
                print(f"❌ Error running ESP32 tester: {e}")
    
    def open_browser_interface(self):
        """Open web interface in browser"""
        print("\n🌐 Opening web interface...")
        webbrowser.open("http://localhost:5000")
        print("✅ Web interface opened in browser")
    
    def show_phone_instructions(self):
        """Show instructions for phone connection"""
        print("\n📱 Phone Connection Instructions")
        print("-" * 40)
        print("For Android phones:")
        print("1. Enable Bluetooth on your phone")
        print("2. Scan for devices and look for 'SmartStethoscope'")
        print("3. Pair with PIN: 1234")
        print("4. Use a Bluetooth terminal app like 'Serial Bluetooth Terminal'")
        print("5. Connect to 'SmartStethoscope'")
        print("6. Send commands:")
        print("   - TEST: Test connection")
        print("   - STATUS: Check ESP32 status")
        print("   - UPLOAD:filename.wav: Upload audio file")
        print("\nAlternatively, use the phone_file_sender.py script to test")
    
    def cleanup(self):
        """Clean up processes"""
        if self.flask_process:
            self.flask_process.terminate()
            print("🛑 Flask server stopped")
    
    def run_automation(self):
        """Run the complete automation process"""
        self.print_header()
        
        try:
            while True:
                print("\n📋 Automation Menu:")
                print("1. 🚀 Start Flask server")
                print("2. 📱 Show ESP32 configuration")
                print("3. 🧪 Test system")
                print("4. 🔌 Test ESP32 file transfer")
                print("5. 🌐 Open web interface")
                print("6. 📱 Show phone instructions")
                print("7. 🏃 Run complete setup")
                print("8. 🛑 Exit")
                
                choice = input("\nSelect option (1-8): ").strip()
                
                if choice == "1":
                    self.start_flask_server()
                    
                elif choice == "2":
                    self.show_esp32_config()
                    
                elif choice == "3":
                    self.test_system()
                    
                elif choice == "4":
                    self.run_esp32_tester()
                    
                elif choice == "5":
                    self.open_browser_interface()
                    
                elif choice == "6":
                    self.show_phone_instructions()
                    
                elif choice == "7":
                    # Complete setup
                    print("\n🏃 Running complete setup...")
                    self.start_flask_server()
                    time.sleep(2)
                    self.test_system()
                    self.show_esp32_config()
                    self.open_browser_interface()
                    self.show_phone_instructions()
                    print("\n✅ Complete setup finished!")
                    
                elif choice == "8":
                    break
                    
                else:
                    print("❌ Invalid option")
        
        except KeyboardInterrupt:
            print("\n🛑 Interrupted by user")
        
        finally:
            self.cleanup()

def main():
    automator = SmartStethoscopeAutomator()
    automator.run_automation()

if __name__ == "__main__":
    main()



