// Keypad and LCD1602 interface. Keys: * decimal point, # OK, C delete, A/B scroll, D menu.
#include <Arduino.h>
#include <Keypad.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include "core.h"

LiquidCrystal_I2C lcd(0x27, 16, 2); 
char keys[4][4] = {{'1','2','3','A'}, {'4','5','6','B'}, {'7','8','9','C'}, {'*','0','#','D'}};
byte rows[4] = {4, 5, 6, 7}, cols[4] = {15, 16, 17, 18};
Keypad keypad(makeKeymap(keys), rows, cols, 4, 4);

void show(const String &a, const String &b) {
  lcd.clear(); lcd.print(a.substring(0, 16));
  lcd.setCursor(0, 1); lcd.print(b.substring(0, 16));
}

// Returns false if D is pressed. An empty entry gives fallback.
bool ask(const char *label, float fallback, float &value) {
  String text;
  while (true) {
    String hint = fallback < 0 ? String("# = skip") : "# = " + String(fallback, 1);
    show(label, text.length() ? text : hint);
    char k = keypad.waitForKey();
    if (k == 'D') return false;
    if (k == '#') { value = text.length() ? text.toFloat() : fallback; return true; }
    if (k == 'C' && text.length()) text.remove(text.length() - 1);
    else if (k == '*' && text.indexOf('.') < 0) text += '.';
    else if (isdigit(k) && text.length() < 8) text += k;
  }
}

void browse(const String *lines, int n) {
  int top = 0;
  while (true) {
    show(lines[top], top + 1 < n ? lines[top + 1] : "");
    char k = keypad.waitForKey();
    if (k == 'D' || k == '#') return;
    if (k == 'B' && top < n - 2) top++;
    if (k == 'A' && top > 0) top--;
  }
}

void singlePrediction() {
  const char *labels[8] = {"Cement kg/m3", "Slag kg/m3", "Fly ash kg/m3", "Water kg/m3",
                           "Superplast kg/m3", "Coarse agg kg/m3", "Fine agg kg/m3", "Age (days)"};
  const float defaults[8] = {540, 0, 0, 162, 2.5, 1040, 676, 28};
  float in[8];
  for (int i = 0; i < 8; i++) if (!ask(labels[i], defaults[i], in[i])) return;
  String lines[2];
  if (!validInputs(in)) { lines[0] = "Impossible"; lines[1] = "values"; }
  else {
    show("Predicting...", "");
    lines[0] = "fc " + String(predictStrength(in), 2) + " MPa";
    lines[1] = outOfRange(in) ? "OUT OF RANGE!" : "In range";
  }
  browse(lines, 2);
}

void showProgress(int p) { lcd.setCursor(0, 1); lcd.print(String(p) + " %  "); }

void mixDesign() {
  float age, target, volume, cement;
  if (!ask("Age (days)", 28, age) || !ask("Target MPa", 40, target) ||
      !ask("Volume m3", 1, volume) || !ask("Cement kg (opt)", -1, cement)) return;
  show("Searching...", "");
  Mix mixes[3];
  int n = designMix(age, target, volume, cement, mixes, showProgress);
  if (!n) { String e[2] = {"No credible mix", "Change inputs"}; browse(e, 2); return; }
  const char *names[7] = {"Cement", "Slag", "Fly ash", "Water", "Superpl", "Coarse", "Fine"};
  static String lines[31];
  int c = 0;
  for (int p = 0; p < n; p++) {
    lines[c++] = "Mix " + String(p + 1) + " (kg)";
    lines[c++] = String(mixes[p].strength, 1) + "MPa w/b " + String(mixes[p].wb, 2);
    for (int i = 0; i < 7; i++) lines[c++] = String(names[i]) + " " + String(mixes[p].q[i], 1);
  }
  lines[c++] = "Trial batches";
  lines[c++] = "are mandatory";
  browse(lines, c);
}

void setup() {
  Wire.begin(8, 9);  
  // Wire.setClock(10000);  // Optional: uncomment only if strange characters appear on the LCD
  lcd.init();
  lcd.backlight();
}

void loop() {
  show("1:Predict", "4:Mix design");
  char k = keypad.waitForKey();
  if (k == '1') singlePrediction();
  if (k == '4') mixDesign();
}
