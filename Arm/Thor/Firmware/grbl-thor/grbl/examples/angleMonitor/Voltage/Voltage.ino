#include <Adafruit_NeoPixel.h>

int analogPin_Ang1 = A0;
int digitalPin_Ang1 = 2;
int Ang1_Offset_Centre = 500;
float Ang1_ValidPercent = 0.10; // 10%

int analogPin_Ang2 = A1;
int digitalPin_Ang2 = 3;
int Ang1_Offset_Centre = 500;
float Ang1_ValidPercent = 0.10; // 10%


// https://learn.adafruit.com/adafruit-neopixel-uberguide/arduino-library-use
uint32_t greenishwhite = strip.Color(0, 64, 0, 64);
#define LED_PIN    6
#define LED_COUNT 60
Adafruit_NeoPixel strip(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);
// Argument 1 = Number of pixels in NeoPixel strip
// Argument 2 = Arduino pin number (most are valid)
// Argument 3 = Pixel type flags, add together as needed:
//   NEO_KHZ800  800 KHz bitstream (most NeoPixel products w/WS2812 LEDs)
//   NEO_KHZ400  400 KHz (classic 'v1' (not v2) FLORA pixels, WS2811 drivers)
//   NEO_GRB     Pixels are wired for GRB bitstream (most NeoPixel products)
//   NEO_RGB     Pixels are wired for RGB bitstream (v1 FLORA pixels, not v2)
//   NEO_RGBW    Pixels are wired for RGBW bitstream (NeoPixel RGBW products)

void setup() {
  //Ang1_Offset_Centre = Ang1_Max / 2; // Set to actual Centre
  //Ang2_Offset_Centre = Ang2_Max / 2; // Set to actual Centre
  
  // Strip Lights  
  strip.begin();
  strip.show(); // Initialize all pixels to 'off'

  // setup Serial
  Serial.begin(9600);

  // Built in LED PIN
  pinMode(LED_BUILTIN, OUTPUT);
  
  // Setup Output Pins
  pinMode(digitalPin_Ang1, OUTPUT);
  //pinMode(digitalPin_Ang2, OUTPUT);
}

void loop() {
  strip.setBrightness(255);
  strip.fill(greenishwhite, 0, count);
  strip.show();
  //strip.clear();
  
  // Check Ang1
  int Ang1_Value = analogRead(analogPin_Ang1);
  float voltage = Ang1_Value * (5.0 / 1023.0);
  makeChoices(Ang1_Value);
  Serial.println(Ang1_Value);



  Serial.println("");
  delay(1000);
}

void makeChoices(Ang1_Value){
  if ((Ang1_Value > Ang1_Offset_Centre + (Ang1_Max*Ang1_ValidPercent)) || (Ang1_Value < Ang1_Offset_Centre - (Ang1_Max*Ang1_ValidPercent))) 
  {
    Serial.println("Setting Ang1 Pin High");
    digitalWrite(digitalPin_Ang1, HIGH);
    digitalWrite(LED_BUILTIN, HIGH);
  }
  else if ((Ang1_Value < (Ang1_Offset_Centre + (Ang1_Max*0.01))) && (Ang1_Value > (Ang1_Offset_Centre - (Ang1_Max*0.01)))) 
  {
    Serial.println("Ang1 Centre!");
    digitalWrite(digitalPin_Ang1, LOW);
    digitalWrite(LED_BUILTIN, LOW);
  }
  else
  {
    Serial.println("Setting Ang1 Pin Low");
    digitalWrite(digitalPin_Ang1, LOW);
    digitalWrite(LED_BUILTIN, LOW);
  }
}
}
