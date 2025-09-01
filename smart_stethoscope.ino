/*
 * Smart Stethoscope - ESP32 Audio Recording and Bluetooth Transmission
 * 
 * This sketch combines audio recording from a microphone and Bluetooth transmission
 * for lung disease detection using an ESP32 microcontroller.
 * 
 * Features:
 * - Records audio from I2S microphone
 * - Saves audio as WAV file to SPIFFS
 * - Transmits WAV file via Bluetooth Classic SPP
 * - Memory management and buffer overflow protection
 * - Modular functions for recording, saving, and transmitting
 * 
 * Hardware Requirements:
 * - ESP32 development board
 * - I2S microphone (e.g., INMP441, SPH0645LM4H-B)
 * - SD card module (optional, for additional storage)
 * 
 * Connections:
 * - I2S Microphone:
 *   - VDD -> 3.3V
 *   - GND -> GND
 *   - SD -> GPIO32 (I2S_DATA)
 *   - SCK -> GPIO14 (I2S_CLK)
 *   - WS -> GPIO15 (I2S_WS)
 *   - SEL -> GND (for INMP441)
 * 
 * Author: Smart Stethoscope Project
 * Date: 2024
 */

#include "driver/i2s.h"
#include "BluetoothSerial.h"
#include "SPIFFS.h"
#include <Arduino.h>

// Check if Bluetooth is available
#if !defined(CONFIG_BT_ENABLED) || !defined(CONFIG_BLUEDROID_ENABLED)
#error Bluetooth is not enabled! Please run `make menuconfig` to enable it
#endif

// I2S Configuration
#define I2S_WS 15
#define I2S_SD 32
#define I2S_SCK 14
#define I2S_PORT I2S_NUM_0
#define BUFFER_SIZE 1024
#define SAMPLE_RATE 16000
#define RECORD_TIME 5  // Recording duration in seconds

// Audio Configuration
#define AUDIO_BITS 16
#define AUDIO_CHANNELS 1
#define WAV_HEADER_SIZE 44

// Bluetooth Configuration
#define BT_DEVICE_NAME "SmartStethoscope"
#define BT_PIN "1234"

// Global variables
BluetoothSerial SerialBT;
bool btConnected = false;
bool isRecording = false;
uint32_t totalSamples = 0;
uint32_t recordedSamples = 0;

// WAV file header structure
struct wav_header_t {
    char riff[4];                // "RIFF"
    uint32_t chunk_size;         // File size - 8
    char wave[4];                // "WAVE"
    char fmt[4];                 // "fmt "
    uint32_t fmt_chunk_size;     // 16 for PCM
    uint16_t audio_format;       // 1 for PCM
    uint16_t num_channels;       // 1 for mono
    uint32_t sample_rate;        // 16000
    uint32_t byte_rate;          // SampleRate * NumChannels * BitsPerSample/8
    uint16_t block_align;        // NumChannels * BitsPerSample/8
    uint16_t bits_per_sample;    // 16
    char data[4];                // "data"
    uint32_t data_chunk_size;    // Size of audio data
};

// Function prototypes
void setupI2S();
void setupBluetooth();
void setupSPIFFS();
void createWavHeader(wav_header_t* header, uint32_t dataSize);
bool recordAudio(const char* filename);
bool transmitFile(const char* filename);
void printStatus(const char* message);
void handleBluetoothCommands();

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    printStatus("Smart Stethoscope Starting...");
    
    // Initialize components
    setupSPIFFS();
    setupI2S();
    setupBluetooth();
    
    printStatus("System Ready - Send 'R' to record, 'T' to transmit");
}

void loop() {
    // Handle Bluetooth commands
    handleBluetoothCommands();
    
    // Check Bluetooth connection status
    if (SerialBT.hasClient() != btConnected) {
        btConnected = SerialBT.hasClient();
        if (btConnected) {
            printStatus("Bluetooth Connected");
        } else {
            printStatus("Bluetooth Disconnected");
        }
    }
    
    delay(100);
}

/**
 * Initialize I2S for microphone input
 */
void setupI2S() {
    printStatus("Setting up I2S...");
    
    i2s_config_t i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_RX),
        .sample_rate = SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
        .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = 8,
        .dma_buf_len = BUFFER_SIZE,
        .use_apll = false,
        .tx_desc_auto_clear = false,
        .fixed_mclk = 0
    };
    
    i2s_pin_config_t pin_config = {
        .bck_io_num = I2S_SCK,
        .ws_io_num = I2S_WS,
        .data_out_num = I2S_PIN_NO_CHANGE,
        .data_in_num = I2S_SD
    };
    
    esp_err_t err = i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
    if (err != ESP_OK) {
        printStatus("I2S driver install failed");
        return;
    }
    
    err = i2s_set_pin(I2S_PORT, &pin_config);
    if (err != ESP_OK) {
        printStatus("I2S pin config failed");
        return;
    }
    
    printStatus("I2S setup complete");
}

/**
 * Initialize Bluetooth Classic SPP
 */
void setupBluetooth() {
    printStatus("Setting up Bluetooth...");
    
    SerialBT.begin(BT_DEVICE_NAME);
    SerialBT.setPin(BT_PIN);
    
    printStatus("Bluetooth ready - Device: " + String(BT_DEVICE_NAME));
}

/**
 * Initialize SPIFFS file system
 */
void setupSPIFFS() {
    printStatus("Initializing SPIFFS...");
    
    if (!SPIFFS.begin(true)) {
        printStatus("SPIFFS initialization failed");
        return;
    }
    
    size_t totalBytes = SPIFFS.totalBytes();
    size_t usedBytes = SPIFFS.usedBytes();
    
    printStatus("SPIFFS initialized - Total: " + String(totalBytes) + " bytes, Used: " + String(usedBytes) + " bytes");
}

/**
 * Create WAV file header
 */
void createWavHeader(wav_header_t* header, uint32_t dataSize) {
    strcpy(header->riff, "RIFF");
    header->chunk_size = dataSize + WAV_HEADER_SIZE - 8;
    strcpy(header->wave, "WAVE");
    strcpy(header->fmt, "fmt ");
    header->fmt_chunk_size = 16;
    header->audio_format = 1;
    header->num_channels = AUDIO_CHANNELS;
    header->sample_rate = SAMPLE_RATE;
    header->bits_per_sample = AUDIO_BITS;
    header->byte_rate = SAMPLE_RATE * AUDIO_CHANNELS * AUDIO_BITS / 8;
    header->block_align = AUDIO_CHANNELS * AUDIO_BITS / 8;
    strcpy(header->data, "data");
    header->data_chunk_size = dataSize;
}

/**
 * Record audio and save as WAV file
 */
bool recordAudio(const char* filename) {
    if (isRecording) {
        printStatus("Already recording!");
        return false;
    }
    
    printStatus("Starting audio recording...");
    isRecording = true;
    
    // Calculate total samples for recording duration
    totalSamples = SAMPLE_RATE * RECORD_TIME;
    recordedSamples = 0;
    
    // Create file
    File file = SPIFFS.open(filename, "wb");
    if (!file) {
        printStatus("Failed to create file: " + String(filename));
        isRecording = false;
        return false;
    }
    
    // Reserve space for WAV header
    wav_header_t header;
    file.write((uint8_t*)&header, WAV_HEADER_SIZE);
    
    // Audio buffer
    int16_t* audioBuffer = (int16_t*)malloc(BUFFER_SIZE * sizeof(int16_t));
    if (!audioBuffer) {
        printStatus("Failed to allocate audio buffer");
        file.close();
        isRecording = false;
        return false;
    }
    
    size_t bytesRead = 0;
    uint32_t totalBytes = 0;
    
    // Record audio
    while (recordedSamples < totalSamples && isRecording) {
        esp_err_t result = i2s_read(I2S_PORT, audioBuffer, BUFFER_SIZE * sizeof(int16_t), &bytesRead, portMAX_DELAY);
        
        if (result == ESP_OK && bytesRead > 0) {
            size_t samplesRead = bytesRead / sizeof(int16_t);
            file.write((uint8_t*)audioBuffer, bytesRead);
            totalBytes += bytesRead;
            recordedSamples += samplesRead;
            
            // Progress indicator
            if (recordedSamples % (SAMPLE_RATE / 2) == 0) {
                int progress = (recordedSamples * 100) / totalSamples;
                printStatus("Recording progress: " + String(progress) + "%");
            }
        }
        
        // Check for stop command
        if (SerialBT.available()) {
            char cmd = SerialBT.read();
            if (cmd == 'S' || cmd == 's') {
                printStatus("Recording stopped by user");
                break;
            }
        }
    }
    
    // Update WAV header with actual data size
    createWavHeader(&header, totalBytes);
    file.seek(0);
    file.write((uint8_t*)&header, WAV_HEADER_SIZE);
    
    // Cleanup
    free(audioBuffer);
    file.close();
    isRecording = false;
    
    printStatus("Recording complete - File: " + String(filename) + " (" + String(totalBytes) + " bytes)");
    return true;
}

/**
 * Transmit WAV file via Bluetooth
 */
bool transmitFile(const char* filename) {
    printStatus("Transmitting file: " + String(filename));
    
    if (!btConnected) {
        printStatus("Bluetooth not connected!");
        return false;
    }
    
    File file = SPIFFS.open(filename, "rb");
    if (!file) {
        printStatus("File not found: " + String(filename));
        return false;
    }
    
    size_t fileSize = file.size();
    printStatus("File size: " + String(fileSize) + " bytes");
    
    // Send file size first
    SerialBT.println("FILE_SIZE:" + String(fileSize));
    delay(100);
    
    // Send file data in chunks
    uint8_t buffer[512];
    size_t bytesRead;
    size_t totalSent = 0;
    
    while ((bytesRead = file.read(buffer, sizeof(buffer))) > 0) {
        SerialBT.write(buffer, bytesRead);
        totalSent += bytesRead;
        
        // Progress indicator
        if (totalSent % 4096 == 0) {
            int progress = (totalSent * 100) / fileSize;
            printStatus("Transmission progress: " + String(progress) + "%");
        }
        
        delay(10); // Small delay to prevent buffer overflow
    }
    
    file.close();
    
    // Send end marker
    SerialBT.println("FILE_END");
    
    printStatus("File transmission complete - " + String(totalSent) + " bytes sent");
    return true;
}

/**
 * Handle Bluetooth commands
 */
void handleBluetoothCommands() {
    if (SerialBT.available()) {
        char command = SerialBT.read();
        
        switch (command) {
            case 'R':
            case 'r':
                if (!isRecording) {
                    recordAudio("/recording.wav");
                } else {
                    printStatus("Recording in progress, send 'S' to stop");
                }
                break;
                
            case 'S':
            case 's':
                if (isRecording) {
                    isRecording = false;
                    printStatus("Recording stopped");
                }
                break;
                
            case 'T':
            case 't':
                transmitFile("/recording.wav");
                break;
                
            case 'L':
            case 'l':
                // List files
                File root = SPIFFS.open("/");
                File file = root.openNextFile();
                while (file) {
                    String fileName = String(file.name());
                    size_t fileSize = file.size();
                    printStatus("File: " + fileName + " (" + String(fileSize) + " bytes)");
                    file = root.openNextFile();
                }
                break;
        }
    }
}

/**
 * Print status messages to both Serial and Bluetooth
 */
void printStatus(const char* message) {
    Serial.println(message);
    if (btConnected) {
        SerialBT.println(message);
    }
}

/**
 * Print status messages with String parameter
 */
void printStatus(String message) {
    printStatus(message.c_str());
}


