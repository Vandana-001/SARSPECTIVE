#include "BluetoothSerial.h"
#include <SPIFFS.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi Configuration - Update these with your network details
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Flask Server Configuration - Update with your computer's IP
const char* serverUrl = "http://YOUR_COMPUTER_IP:5000/predict";

BluetoothSerial SerialBT;
File audioFile;
bool fileTransferComplete = false;
unsigned long fileSize = 0;

void setup() {
  Serial.begin(115200);
  Serial.println("\n🫁 Smart Stethoscope ESP32 Starting...");

  // Initialize SPIFFS
  if (!SPIFFS.begin(true)) {
    Serial.println("❌ SPIFFS Mount Failed");
    return;
  }
  Serial.println("✅ SPIFFS initialized");

  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("🔌 Connecting to WiFi");
  int wifiAttempts = 0;
  while (WiFi.status() != WL_CONNECTED && wifiAttempts < 20) {
    delay(500);
    Serial.print(".");
    wifiAttempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ WiFi connected");
    Serial.print("📡 IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n❌ WiFi connection failed");
    Serial.println("⚠️  Continuing without WiFi - files will be saved locally only");
  }

  // Start Bluetooth
  SerialBT.begin("ESP32_Stethoscope");
  Serial.println("📱 Bluetooth Started. Device name: ESP32_Stethoscope");
  Serial.println("📲 Pair your Android device and send the audio file");
  Serial.println("🌐 Server URL: " + String(serverUrl));
}

void loop() {
  // Check if Bluetooth data is available
  while (SerialBT.available()) {
    // Open file if not already open
    if (!audioFile) {
      audioFile = SPIFFS.open("/received.wav", FILE_WRITE);
      if (!audioFile) {
        Serial.println("❌ File open failed!");
        return;
      }
      Serial.println("📁 Started receiving audio file...");
      fileSize = 0;
    }

    // Read one byte from Bluetooth
    uint8_t incoming = SerialBT.read();

    // Write that byte to file
    audioFile.write(incoming);
    fileSize++;

    // Show progress every 1KB
    if (fileSize % 1024 == 0) {
      Serial.printf("📊 Received: %d KB\r", fileSize / 1024);
    }
  }

  // If file is open and Bluetooth disconnected → close the file
  if (audioFile && !SerialBT.connected() && SerialBT.hasClient()) {
    audioFile.close();
    fileTransferComplete = true;

    Serial.println("\n✅ File transfer complete!");
    Serial.printf("📄 Saved as /received.wav (%d bytes)\n", fileSize);

    // Send file to server if WiFi is connected
    if (WiFi.status() == WL_CONNECTED) {
      delay(1000); // Give time for Bluetooth to fully disconnect
      sendAudioToServer();
    } else {
      Serial.println("⚠️  WiFi not connected - file saved locally only");
    }
  }

  // Reset transfer complete flag when new connection is made
  if (!fileTransferComplete && SerialBT.connected()) {
    fileTransferComplete = false;
  }
}

void sendAudioToServer() {
  Serial.println("\n🌐 Sending audio to server...");

  if (!SPIFFS.exists("/received.wav")) {
    Serial.println("❌ Audio file not found in SPIFFS");
    return;
  }

  HTTPClient http;
  http.setTimeout(30000); // 30 second timeout

  // Open the file for reading
  File audioFile = SPIFFS.open("/received.wav", FILE_READ);
  if (!audioFile) {
    Serial.println("❌ Failed to open audio file for reading");
    return;
  }

  // Get file size
  size_t fileSize = audioFile.size();
  Serial.printf("📊 File size: %d bytes\n", fileSize);

  // Create multipart form data boundary
  String boundary = "----ESP32Boundary" + String(random(1000000));
  String contentType = "multipart/form-data; boundary=" + boundary;

  // Start HTTP connection
  http.begin(serverUrl);
  http.addHeader("Content-Type", contentType);

  // Build the multipart body
  String bodyStart = "--" + boundary + "\r\n";
  bodyStart += "Content-Disposition: form-data; name=\"audio\"; filename=\"received.wav\"\r\n";
  bodyStart += "Content-Type: audio/wav\r\n\r\n";

  String bodyEnd = "\r\n--" + boundary + "--\r\n";

  // Calculate total content length
  size_t contentLength = bodyStart.length() + fileSize + bodyEnd.length();

  Serial.printf("📤 Sending request with content length: %d bytes\n", contentLength);

  // Send the request
  int httpResponseCode = http.sendRequest("POST", [&](WiFiClient* client) -> size_t {
    // Send the start of the multipart body
    client->print(bodyStart);

    // Send the file data in chunks
    uint8_t buffer[1024];
    size_t bytesRead = 0;
    size_t totalSent = 0;

    while (audioFile.available()) {
      bytesRead = audioFile.read(buffer, sizeof(buffer));
      if (bytesRead > 0) {
        client->write(buffer, bytesRead);
        totalSent += bytesRead;

        // Progress indicator
        if (totalSent % (fileSize / 10) == 0) {
          Serial.printf("📤 Upload progress: %d%%\r", (totalSent * 100) / fileSize);
        }
      }
    }

    // Send the end of the multipart body
    client->print(bodyEnd);

    return contentLength;
  });

  audioFile.close();

  // Check the response
  if (httpResponseCode > 0) {
    Serial.printf("\n✅ HTTP Response code: %d\n", httpResponseCode);

    String response = http.getString();
    Serial.println("📥 Server response:");
    Serial.println(response);

    // Parse JSON response
    StaticJsonDocument<1024> doc;
    DeserializationError error = deserializeJson(doc, response);

    if (!error) {
      bool success = doc["success"];
      if (success) {
        const char* prediction = doc["prediction"];
        float confidence = doc["confidence"];

        Serial.println("\n🎯 PREDICTION RESULT:");
        Serial.printf("   Diagnosis: %s\n", prediction);
        Serial.printf("   Confidence: %.1f%%\n", confidence * 100);

        // Print all probabilities
        JsonObject probabilities = doc["probabilities"];
        Serial.println("   All probabilities:");
        for (JsonPair kv : probabilities) {
          Serial.printf("     %s: %.1f%%\n", kv.key().c_str(), kv.value().as<float>() * 100);
        }
      } else {
        const char* error_msg = doc["error"];
        Serial.printf("❌ Server error: %s\n", error_msg);
      }
    } else {
      Serial.println("❌ Failed to parse server response");
    }
  } else {
    Serial.printf("❌ HTTP request failed: %s\n", http.errorToString(httpResponseCode).c_str());
  }

  http.end();
  Serial.println("🔄 Ready for next audio file");
}

// Helper function to check if Bluetooth was recently connected
bool SerialBT::hasClient() {
  // This is a simple check - in a real implementation you might track connection state
  return true;
}
