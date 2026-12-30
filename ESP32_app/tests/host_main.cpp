// PC test harness: "p <8 inputs>" or "d <age> <target> <volume> <cement>" on stdin.
#include <cstdio>
#include "core.h"

int main() {
  char c;
  while (scanf(" %c", &c) == 1) {
    float v[8];
    int n = c == 'p' ? 8 : 4;
    for (int i = 0; i < n; i++) if (scanf("%f", &v[i]) != 1) return 1;
    if (c == 'p') { printf("%.6f\n", predictStrength(v)); continue; }
    Mix m[3];
    int count = designMix(v[0], v[1], v[2], v[3], m);
    for (int k = 0; k < count; k++) {
      for (int i = 0; i < 7; i++) printf("%.4f ", m[k].q[i]);
      printf("%.4f\n", m[k].strength);
    }
  }
}
