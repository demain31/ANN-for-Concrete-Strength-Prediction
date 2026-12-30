// Prediction and mix design. No Arduino dependency, so it also runs on a PC.
#pragma once

struct Mix { float q[7]; float strength, wb; };   // q in kg for the requested volume

bool validInputs(const float in[8]);   // cement, slag, fly ash, water, SP, coarse, fine, age
bool outOfRange(const float in[8]);
float predictStrength(const float in[8]);
// cement < 0 means free. Returns the number of mixes (0 to 3).
int designMix(float age, float target, float volume, float cement, Mix out[3],
              void (*progress)(int percent) = nullptr);
