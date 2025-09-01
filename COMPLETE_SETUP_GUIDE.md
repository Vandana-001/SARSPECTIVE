# 🚀 Complete Setup Guide: Smart Stethoscope System
### Android → ESP32 → Flask Server → ML Prediction

This guide will walk you through setting up your complete IoT audio classification system from scratch. We'll cover every step in detail, explaining what each command does and why we need it.

---

## 📋 System Overview

Your project has 3 main components:
1. **Android App** → Records audio and sends to ESP32 via Bluetooth
2. **ESP32 Microcontroller** → Receives audio, connects to WiFi, forwards to server
3. **Flask Backend Server** → Processes audio with ML model and returns predictions

---

## 🛠️ PART 1: Prerequisites & Environment Setup

### Step 1.1: Install Required Software

#### On Windows:

**1. Install Python (3.8 or newer)**
```bash
# Download from https://python.org/downloads/
# During installation, CHECK "Add Python to PATH"
# Verify installation:
python --version
```
*This command checks if Python is installed correctly. You should see something like "Python 3.11.0"*

**2. Install Arduino IDE**
```bash
# Download from https://arduino.cc/downloads
# This is needed to program your ESP32 microcontroller
```

**3. Install Android Studio**
```bash
# Download from https://developer.android.com/studio
# This is needed to build and install the Android app
```

### Step 1.2: Set Up Python Environment

**1. Open Command Prompt (cmd) and navigate to your project folder:**
```bash
cd "C:\Users\Dell\Downloads\vs code"
```
*This command changes your current directory to where your project files are located*

**2. Create a virtual environment (recommended):**
```bash
python -m venv venv
```
*This creates an isolated Python environment for your project to avoid conflicts with other projects*

**3. Activate the virtual environment:**
```bash
# On Windows:
venv\Scripts\activate

# You should see (venv) appear at the beginning of your command prompt
```
*This activates the virtual environment. All Python packages will be installed here*

**4. Install Flask backend dependencies:**
```bash
pip install -r flask_requirements.txt
```
*This command reads the flask_requirements.txt file and installs all the Python libraries your Flask server needs*

**What this installs:**
- `Flask` - Web framework for creating the API server
- `TensorFlow` - Machine learning library for running your model
- `librosa` - Audio processing library
- `numpy` - Numerical computing library
- And other dependencies for audio processing and ML

---

## 🌐 PART 2: Backend Server Setup

### Step 2.1: Prepare Your Environment

**1. Make sure you're in the project directory:**
```bash
cd "C:\Users\Dell\Downloads\vs code"
```

**2. Check that your model file exists:**
```bash
dir yamnet_transfer_model.keras
```
*This checks if your trained ML model file is in the correct location*

If the file doesn't exist, you'll see an error. Make sure your trained model is saved as `yamnet_transfer_model.keras` in this folder.

### Step 2.2: Find Your Computer's IP Address

**Your ESP32 needs to know your computer's IP address to send data to it.**

```bash
ipconfig
```
*This shows your network configuration. Look for "IPv4 Address" under your WiFi adapter*

**Example output:**
```
Wireless LAN adapter Wi-Fi:
   IPv4 Address. . . . . . . . . : 192.168.1.100
```

**📝 IMPORTANT: Write down this IP address! You'll need it for the ESP32 code.**

### Step 2.3: Start the Flask Server

**1. Run the Flask server:**
```bash
python flask_server.py
```

**What you should see:**
```
🫁 Smart Stethoscope Backend Server
==================================================
Loading models...
✅ YAMNet loaded successfully
✅ Custom model loaded successfully
✅ Models loaded successfully

🚀 Starting Flask server...
   📡 Server will be available at: http://localhost:5000
   📱 ESP32 should send requests to: http://YOUR_IP:5000/predict
   🛑 Press Ctrl+C to stop the server
==================================================
* Running on all addresses (0.0.0.0)
* Running on http://127.0.0.1:5000
* Running on http://192.168.1.100:5000
```

**2. Verify the server is working:**

Open your web browser and go to: `http://localhost:5000`

You should see a webpage with server status and API information.

**3. Test the health endpoint:**

Go to: `http://localhost:5000/health`

You should see JSON response like:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00",
  "models_loaded": true
}
```

**✅ If you see this, your backend server is working correctly!**

---

## 🔌 PART 3: ESP32 Setup

### Step 3.1: Configure Arduino IDE

**1. Open Arduino IDE**

**2. Add ESP32 Board Support:**
- Go to `File` → `Preferences`
- In "Additional Board Manager URLs", add:
  ```
  https://dl.espressif.com/dl/package_esp32_index.json
  ```
- Click OK
- Go to `Tools` → `Board` → `Boards Manager`
- Search for "esp32" and install "ESP32 by Espressif Systems"

**3. Select ESP32 Board:**
- Go to `Tools` → `Board` → `ESP32 Arduino` → `ESP32 Dev Module`

### Step 3.2: Update ESP32 Code

**1. Open the ESP32 code file:**
- In Arduino IDE, open: `esp32_wifi_http.ino`

**2. Update WiFi credentials (Lines 21-22):**
```cpp
const char* WIFI_SSID = "YOUR_ACTUAL_WIFI_NAME";        // Replace with your WiFi name
const char* WIFI_PASSWORD = "YOUR_ACTUAL_WIFI_PASSWORD"; // Replace with your WiFi password
```

**Example:**
```cpp
const char* WIFI_SSID = "MyHomeWiFi";
const char* WIFI_PASSWORD = "mypassword123";
```

**3. Update server IP address (Line 25):**
```cpp
const char* SERVER_URL = "http://192.168.1.100:5000/predict"; // Replace with YOUR computer's IP
```

**Replace `192.168.1.100` with the IP address you found in Step 2.2**

### Step 3.3: Upload Code to ESP32

**1. Connect ESP32 to computer via USB cable**

**2. Select the correct port:**
- Go to `Tools` → `Port` → Select your ESP32's port (usually COM3, COM4, etc.)

**3. Upload the code:**
- Click the "Upload" button (arrow icon) in Arduino IDE
- Wait for compilation and upload to complete

**4. Monitor serial output:**
- Open `Tools` → `Serial Monitor`
- Set baud rate to `115200`
- You should see:
```
🚀 Smart Stethoscope Starting...
💾 SPIFFS initialized
🔵 Bluetooth ready - Device: SmartStethoscope
📶 Connecting to WiFi...
✅ WiFi Connected!
   IP Address: 192.168.1.101
✅ System Ready!
📱 Waiting for Android app to connect...
```

**✅ If you see "WiFi Connected!" your ESP32 is properly configured!**

---

## 📱 PART 4: Android App Setup

### Step 4.1: Create Simple Android App

Since I don't see an existing Android app in your workspace, I'll help you create a basic one:

**1. Open Android Studio**

**2. Create a new project:**
- Choose "Empty Activity"
- Name: "SmartStethoscope"
- Language: Kotlin
- Minimum SDK: API 21

**3. Add permissions to `AndroidManifest.xml`:**
```xml
<uses-permission android:name="android.permission.BLUETOOTH" />
<uses-permission android:name="android.permission.BLUETOOTH_ADMIN" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
```

**4. Add dependencies to `app/build.gradle`:**
```gradle
dependencies {
    implementation 'androidx.core:core-ktx:1.7.0'
    implementation 'androidx.appcompat:appcompat:1.6.1'
    implementation 'com.google.android.material:material:1.8.0'
    implementation 'androidx.constraintlayout:constraintlayout:2.1.4'
}
```

### Step 4.2: Basic App Implementation

For this guide, I'll provide you with a simple test approach:

**1. Use a Bluetooth Terminal App:**
- Download "Serial Bluetooth Terminal" from Google Play Store
- This will let you test the ESP32 communication without building a full app

**2. Connect to ESP32:**
- Open the Bluetooth Terminal app
- Scan for devices and connect to "SmartStethoscope"
- PIN: 1234

**3. Test commands:**
- Send: `PING` (should receive `PONG`)
- Send: `STATUS` (should receive WiFi status)

---

## 🧪 PART 5: End-to-End Testing

### Step 5.1: Start All Components

**1. Start Flask Server:**
```bash
cd "C:\Users\Dell\Downloads\vs code"
venv\Scripts\activate
python flask_server.py
```
*Keep this terminal window open*

**2. Power on ESP32:**
- Your ESP32 should connect to WiFi automatically
- Check Serial Monitor for "✅ WiFi Connected!" message

**3. Connect Android/Bluetooth Terminal:**
- Connect via Bluetooth to "SmartStethoscope"

### Step 5.2: Test Audio File Transfer

**For testing, we'll simulate audio file transfer:**

**1. Prepare a test audio file:**
- Place a small .wav file in your project directory
- Rename it to `test.wav`

**2. Test the Flask server with a file:**
```bash
# Open another command prompt
cd "C:\Users\Dell\Downloads\vs code"
curl -X POST -F "audio=@test.wav" http://localhost:5000/predict
```

**You should see a JSON response like:**
```json
{
  "success": true,
  "prediction": "Healthy",
  "confidence": 0.85,
  "probabilities": {
    "Healthy": 0.85,
    "Asthma": 0.10,
    "COPD": 0.03,
    "Bronchial": 0.01,
    "Pneumonia": 0.01
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "filename": "test.wav"
}
```

### Step 5.3: Monitor the Complete Flow

**When everything is working:**

1. **Flask Server Terminal** shows:
   ```
   📁 File saved: 20240115_103000_test.wav
   🎯 Prediction: Healthy (0.85)
   ```

2. **ESP32 Serial Monitor** shows:
   ```
   📁 Receiving file: test.wav
   ✅ File received: test.wav
   🌐 Sending to server...
   ✅ File sent to server successfully
   📡 Server response code: 200
   ```

3. **Android/Bluetooth Terminal** receives:
   ```
   SERVER_RESPONSE:{"success":true,"prediction":"Healthy",...}
   ```

---

## 🚨 Common Errors & Troubleshooting

### Error 1: "ConnectionRefusedError" when starting Flask server

**Problem:** Another program is using port 5000

**Solution:**
```bash
# Kill any process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F

# Or change port in flask_server.py:
app.run(host='0.0.0.0', port=5001, debug=True)
```

### Error 2: ESP32 won't connect to WiFi

**Problem:** Wrong WiFi credentials or network issues

**Solution:**
1. Double-check SSID and password in code
2. Make sure WiFi network is 2.4GHz (ESP32 doesn't support 5GHz)
3. Check if network has special characters in name/password

### Error 3: "Model file not found"

**Problem:** `yamnet_transfer_model.keras` is missing

**Solution:**
1. Make sure your trained model file is in the project directory
2. Check the exact filename (case-sensitive)
3. Retrain model if necessary

### Error 4: ESP32 can't reach Flask server

**Problem:** Firewall blocking connection or wrong IP

**Solution:**
1. Check Windows Firewall settings
2. Verify IP address with `ipconfig`
3. Test server URL in browser: `http://YOUR_IP:5000`

### Error 5: Bluetooth connection fails

**Problem:** Bluetooth pairing issues

**Solution:**
1. Clear Bluetooth cache on Android
2. Make sure ESP32 is discoverable
3. Try different Bluetooth terminal app

---

## 📊 Expected Results

When everything works correctly:

1. **Flask Server** loads models and starts successfully
2. **ESP32** connects to WiFi and shows IP address
3. **Android** can connect via Bluetooth to ESP32
4. **Audio files** transfer from Android → ESP32 → Flask Server
5. **ML Predictions** return from server through ESP32 to Android

**Final output should be disease predictions like:**
- "Healthy" (85% confidence)
- "Asthma" (78% confidence)
- "COPD" (92% confidence)
- etc.

---

## 🎯 Next Steps

1. **Build full Android app** with proper UI
2. **Add audio recording** functionality to Android
3. **Implement proper error handling** in all components
4. **Add data visualization** in Android app
5. **Deploy Flask server** to cloud for remote access

---

## 📞 Getting Help

If you encounter issues:

1. **Check each component individually**
2. **Review error messages carefully**
3. **Verify network connectivity**
4. **Test with smaller audio files first**
5. **Monitor serial output for debugging**

**Remember:** This is a complex system with multiple components. Test each part separately before testing the full workflow!

---

**🏆 Congratulations! You now have a complete IoT audio classification system running!**



