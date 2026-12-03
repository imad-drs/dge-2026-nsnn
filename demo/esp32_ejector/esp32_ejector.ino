// Smart QC ejector: receives "E<delay_ms>\n" on USB serial (or GET /eject?d=<ms> on Wi-Fi)
// and pulses the ejector output after the camera-to-ejector travel time.
// Demo hardware: LED or 5V relay module on EJECT_PIN, or a servo flap (SG90) on SERVO_PIN.
// Real line: EJECT_PIN drives a 24V solenoid air valve via an opto-isolated relay / PLC input.
//
// Board: any ESP32 (ESP32 Dev Module). Libraries: none for serial mode. WiFi.h + WebServer.h ship with the core.

#include <WiFi.h>
#include <WebServer.h>

#define USE_WIFI   0            // 1 = also accept HTTP GET /eject
const char* SSID = "your-ssid";
const char* PASS = "your-pass";

const int EJECT_PIN   = 2;      // on-board LED on most dev boards; also wire relay IN here
const int PULSE_MS    = 80;     // solenoid open time [ASSUMPTION: 50-100 ms typical air-jet pulse]
const int MAX_PENDING = 32;     // products in flight between camera and ejector

unsigned long due[MAX_PENDING]; // FIFO of eject times (a line has several products in flight)
int head = 0, tail = 0;
unsigned long pulseEnd = 0;
unsigned long ejectCount = 0;

WebServer server(80);

void schedule(long delayMs) {
  int next = (tail + 1) % MAX_PENDING;
  if (next == head) { Serial.println("ERR queue full"); return; }
  due[tail] = millis() + (delayMs > 0 ? delayMs : 0);
  tail = next;
}

void handleEject() {
  long d = server.hasArg("d") ? server.arg("d").toInt() : 0;
  schedule(d);
  server.send(200, "text/plain", "OK");
}

void setup() {
  Serial.begin(115200);
  pinMode(EJECT_PIN, OUTPUT);
  digitalWrite(EJECT_PIN, LOW);
#if USE_WIFI
  WiFi.begin(SSID, PASS);
  while (WiFi.status() != WL_CONNECTED) { delay(300); Serial.print("."); }
  Serial.print("\nEjector at http://"); Serial.print(WiFi.localIP()); Serial.println("/eject");
  server.on("/eject", handleEject);
  server.begin();
#endif
  Serial.println("READY");
}

void loop() {
  // 1) commands from the PC: "E500\n" = eject in 500 ms
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    if (line.length() && line[0] == 'E') schedule(line.substring(1).toInt());
  }
#if USE_WIFI
  server.handleClient();
#endif
  // 2) fire the oldest due eject (non-blocking: never use delay() here)
  unsigned long now = millis();
  if (head != tail && (long)(now - due[head]) >= 0 && pulseEnd == 0) {
    digitalWrite(EJECT_PIN, HIGH);
    pulseEnd = now + PULSE_MS;
    head = (head + 1) % MAX_PENDING;
    Serial.print("EJECT "); Serial.println(++ejectCount);
  }
  if (pulseEnd && (long)(now - pulseEnd) >= 0) {
    digitalWrite(EJECT_PIN, LOW);
    pulseEnd = 0;
  }
}
