#include "core.h"
#include <math.h>
#include <algorithm>
#include "model_data.h"

static float activate(int code, float x, float &d) {
  float s;
  switch (code) {
    case 0: s = 1 / (1 + expf(-x)); d = s * (1 - s); return s;
    case 2: s = tanhf(x); d = 1 - s * s; return s;
    case 3: d = x > 0; return x > 0 ? x : 0;
    case 4: d = x > 0 ? 1 : 0.01f; return d * x;
    case 5: if (x > 0) { d = 1; return x; } d = expf(x); return d - 1;
    case 6: s = 1 / (1 + expf(-x)); d = s + x * s * (1 - s); return x * s;
    case 7: if (x > 0) { d = 1.0507f; return d * x; }
            d = 0.010507f * expf(x); return d - 0.010507f;
    default: d = 1; return x;
  }
}

// Yeo-Johnson transform and its derivative.
static float yeo(float x, float l, float &d) {
  float p = x >= 0 ? l : 2 - l, a = fabsf(x);
  float t = fabsf(p) < 1e-7f ? log1pf(a) : (powf(a + 1, p) - 1) / p;
  d = powf(a + 1, p - 1);
  return x >= 0 ? t : -t;
}

static float yeoInverse(float t, float l, float &d) {
  float p = t >= 0 ? l : 2 - l, a = fabsf(t);
  float x = fabsf(p) < 1e-7f ? expm1f(a) : powf(a * p + 1, 1 / p) - 1;
  d = powf(x + 1, 1 - p);
  return t >= 0 ? x : -x;
}

// Average of all folds. If grad is given, also the derivative for the 7 dosages.
static float ensemble(const float q[7], float age, float *grad) {
  const float eps = 1e-6f;
  float binder = q[0] + q[1] + q[2], B = binder + eps, agg = q[5] + q[6] + eps;
  float logAge = log1pf(age);
  float f[11] = {q[0], q[1], q[2], q[3], q[4], q[5], q[6],
                 q[3] / B, logAge, q[0] * logAge, binder / agg};
  float df[11] = {0}, total = 0;
  for (int k = 0; k < N_FOLDS; k++) {
    const Fold &m = FOLDS[k];
    float a[MAX_DEPTH + 1][MAX_WIDTH], slope[MAX_DEPTH][MAX_WIDTH], xs[11], d;
    for (int i = 0; i < 11; i++) {
      a[0][i] = (yeo(f[i], m.x_lambda[i], d) - m.x_mean[i]) / m.x_scale[i];
      xs[i] = d / m.x_scale[i];
    }
    for (int l = 0; l < m.n_layers; l++) {
      const Layer &y = m.layers[l];
      for (int j = 0; j < y.n_out; j++) {
        float z = y.b[j];
        for (int i = 0; i < y.n_in; i++) z += a[l][i] * y.w[i * y.n_out + j];
        a[l + 1][j] = activate(y.act[j], z, slope[l][j]);
      }
    }
    total += yeoInverse(a[m.n_layers][0] * m.y_scale + m.y_mean, m.y_lambda, d);
    if (!grad) continue;
    float back[MAX_WIDTH], prev[MAX_WIDTH];
    back[0] = d * m.y_scale;
    for (int l = m.n_layers - 1; l >= 0; l--) {
      const Layer &y = m.layers[l];
      for (int i = 0; i < y.n_in; i++) {
        prev[i] = 0;
        for (int j = 0; j < y.n_out; j++) prev[i] += back[j] * slope[l][j] * y.w[i * y.n_out + j];
      }
      std::copy(prev, prev + y.n_in, back);
    }
    for (int i = 0; i < 11; i++) df[i] += back[i] * xs[i];
  }
  if (grad) {
    for (int i = 0; i < 7; i++) grad[i] = df[i];
    for (int i = 0; i < 3; i++) grad[i] += -df[7] * q[3] / (B * B) + df[10] / agg;
    grad[3] += df[7] / B;
    grad[0] += df[9] * logAge;
    for (int i = 5; i < 7; i++) grad[i] -= df[10] * binder / (agg * agg);
    for (int i = 0; i < 7; i++) grad[i] /= N_FOLDS;
  }
  return total / N_FOLDS;
}

bool validInputs(const float in[8]) {
  for (int i = 0; i < 8; i++) if (!isfinite(in[i]) || in[i] < 0) return false;
  return in[7] > 0 && in[0] + in[1] + in[2] > 0 && in[5] + in[6] > 0;
}

bool outOfRange(const float in[8]) {
  for (int i = 0; i < 8; i++) if (in[i] < TRAIN_MIN[i] || in[i] > TRAIN_MAX[i]) return true;
  return false;
}

float predictStrength(const float in[8]) { return ensemble(in, in[7], nullptr); }

int designMix(float age, float target, float volume, float cement, Mix out[3],
              void (*progress)(int)) {
  const float DENSITY[7] = {3150, 2900, 2300, 1000, 1100, 2650, 2600};
  const float AIR = 0.02f, WB_MIN = 0.27f, WB_MAX = 0.90f;
  const int STARTS = 12, STEPS = 400;
  if (age < 1 || age > 365 || target <= 0 || volume <= 0) return 0;
  float fixed = cement < 0 ? -1 : cement / volume;
  if (fixed >= 0 && (fixed < TRAIN_MIN[0] || fixed > TRAIN_MAX[0])) return 0;

  static float dist[N_REF];
  static int order[N_REF];
  for (int r = 0; r < N_REF; r++) {
    const float *row = REF + 9 * r;
    dist[r] = fabsf(row[8] - target) / 5 + fabsf(logf(row[7]) - logf(age));
    if (fixed >= 0) dist[r] += fabsf(row[0] - fixed) / 50;
    order[r] = r;
  }
  std::stable_sort(order, order + N_REF, [](int a, int b) { return dist[a] < dist[b]; });

  float x[STARTS][7], strength[STARTS], wb[STARTS];
  bool valid[STARTS];
  for (int s = 0; s < STARTS; s++) {
    float first[7], m[7] = {0}, v[7] = {0}, p1 = 1, p2 = 1, g[7];
    for (int i = 0; i < 7; i++) first[i] = x[s][i] = REF[9 * order[s] + i];
    if (fixed >= 0) first[0] = x[s][0] = fixed;
    for (int step = 1; step <= STEPS; step++) {
      float *q = x[s];
      float err = (ensemble(q, age, g) - target) / 4, volErr = AIR - 1;
      for (int i = 0; i < 7; i++) volErr += q[i] / DENSITY[i];
      float binder = q[0] + q[1] + q[2], r = q[3] / binder;
      float excess = 200 * (fmaxf(r - WB_MAX, 0) - fmaxf(WB_MIN - r, 0));
      for (int i = 0; i < 7; i++) g[i] = g[i] * err + 800 * volErr / DENSITY[i];
      g[3] += excess / binder;
      for (int i = 0; i < 3; i++) g[i] -= excess * r / binder;
      p1 *= 0.9f; p2 *= 0.999f;
      float rate = 0.02f * (1 - 0.95f * step / STEPS);
      for (int i = 0; i < 7; i++) {
        float span = TRAIN_MAX[i] - TRAIN_MIN[i];
        float gi = g[i] * span + 0.1f * (q[i] - first[i]) / span;
        if (i == 0 && fixed >= 0) gi = 0;
        m[i] = 0.9f * m[i] + 0.1f * gi;
        v[i] = 0.999f * v[i] + 0.001f * gi * gi;
        float move = (m[i] / (1 - p1)) / (sqrtf(v[i] / (1 - p2)) + 1e-8f);
        q[i] = fminf(fmaxf(q[i] - rate * move * span, TRAIN_MIN[i]), TRAIN_MAX[i]);
      }
      if (progress && step % 100 == 0) progress(100 * (s * STEPS + step) / (STARTS * STEPS));
    }
    float litres = AIR;
    for (int i = 0; i < 7; i++) litres += x[s][i] / DENSITY[i];
    strength[s] = ensemble(x[s], age, nullptr);
    wb[s] = x[s][3] / (x[s][0] + x[s][1] + x[s][2]);
    valid[s] = fabsf(strength[s] - target) <= 1 && fabsf(litres - 1) <= 0.02f &&
               wb[s] >= WB_MIN - 0.01f && wb[s] <= WB_MAX + 0.01f;
  }
  int rank[STARTS], chosen[3], n = 0;
  for (int s = 0; s < STARTS; s++) rank[s] = s;
  std::sort(rank, rank + STARTS, [&](int a, int b) {
    return fabsf(strength[a] - target) < fabsf(strength[b] - target); });
  for (int k = 0; k < STARTS && n < 3; k++) {
    int i = rank[k];
    bool distinct = valid[i];
    for (int c = 0; c < n && distinct; c++) {
      float gap = 0;
      for (int j = 0; j < 7; j++)
        gap = fmaxf(gap, fabsf(x[i][j] - x[chosen[c]][j]) / (TRAIN_MAX[j] - TRAIN_MIN[j]));
      distinct = gap > 0.08f;
    }
    if (!distinct) continue;
    chosen[n] = i;
    for (int j = 0; j < 7; j++) out[n].q[j] = x[i][j] * volume;
    out[n].strength = strength[i];
    out[n++].wb = wb[i];
  }
  return n;
}
