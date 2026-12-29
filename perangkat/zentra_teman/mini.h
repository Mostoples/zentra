// Tara Mini di jam: pengenal maksud ucapan tanpa internet. Hitungan sama dengan mini/fitur.py, mini/ekspor.py, dan src/mini.js.
// Fitur dihitung sambil merekam (satu bingkai per 20 ms), jadi suara mentah tidak pernah disimpan.
#pragma once
#include <math.h>
#include <string.h>
#include "mini_bobot.h"
#define MINI_N 512
#define MINI_HOP 320
#define MINI_MEL 32
#define MINI_T 150
struct Mini {
  float jen[MINI_N], re[MINI_N], im[MINI_N], hann[MINI_N], kos[MINI_N / 2], sn[MINI_N / 2], tepi[MINI_MEL + 2];
  int16_t lg[MINI_T][MINI_MEL];        // log2 energi x 256
  int8_t a[MINI_T * 64], b[MINI_T * 64];
  float p[MINI_KELAS];
  int isi, n;
  void siap() {
    for (int i = 0; i < MINI_N; i++) hann[i] = .5f - .5f * cosf(2 * (float)M_PI * i / MINI_N);
    for (int i = 0; i < MINI_N / 2; i++) { kos[i] = cosf(2 * (float)M_PI * i / MINI_N); sn[i] = -sinf(2 * (float)M_PI * i / MINI_N); }
    float lo = 2595 * log10f(1 + 100 / 700.f), hi = 2595 * log10f(1 + 7000 / 700.f);
    for (int i = 0; i < MINI_MEL + 2; i++) tepi[i] = 700 * (powf(10, (lo + (hi - lo) * i / (MINI_MEL + 1)) / 2595) - 1) * MINI_N / 16000;
    mulai();
  }
  void mulai() { isi = n = 0; }
  bool penuh() const { return n >= MINI_T; }
  void suara(const int16_t *x, int m) { // potongan rekaman, panjang bebas
    while (m > 0 && n < MINI_T) {
      int k = MINI_N - isi < m ? MINI_N - isi : m;
      for (int i = 0; i < k; i++) jen[isi + i] = x[i] / 32768.f;
      isi += k; x += k; m -= k;
      if (isi == MINI_N) { bingkai(); memmove(jen, jen + MINI_HOP, (MINI_N - MINI_HOP) * sizeof(float)); isi = MINI_N - MINI_HOP; }
    }
  }
  void bingkai() {
    for (int i = 0; i < MINI_N; i++) { re[i] = jen[i] * hann[i]; im[i] = 0; }
    for (int i = 1, j = 0; i < MINI_N; i++) { int t = MINI_N >> 1; for (; j & t; t >>= 1) j ^= t; j ^= t; if (i < j) { float v = re[i]; re[i] = re[j]; re[j] = v; } }
    for (int s = 2; s <= MINI_N; s <<= 1) for (int h = s >> 1, d = MINI_N / s, i = 0; i < MINI_N; i += s) for (int k = 0; k < h; k++) {
      float c = kos[k * d], e = sn[k * d]; int u = i + k, v = u + h;
      float x = re[v] * c - im[v] * e, y = re[v] * e + im[v] * c;
      re[v] = re[u] - x; im[v] = im[u] - y; re[u] += x; im[u] += y;
    }
    for (int k = 0; k <= MINI_N / 2; k++) re[k] = re[k] * re[k] + im[k] * im[k];
    for (int m = 0; m < MINI_MEL; m++) {
      float e = 1e-3f, l = tepi[m], c = tepi[m + 1], r = tepi[m + 2];
      for (int k = (int)ceilf(l); k < r && k <= MINI_N / 2; k++) { float w = k < c ? (k - l) / (c - l) : (r - k) / (r - c); if (w > 0) e += w * re[k]; }
      lg[n][m] = (int16_t)lroundf(log2f(e) * 256);
    }
    n++;
  }
  // mengembalikan nomor kelas; peluang di p[]
  int tebak() {
    if (!n) return MINI_KELAS - 1;
    memset(a, 0, MINI_T * MINI_MEL);
    for (int m = 0; m < MINI_MEL; m++) {
      int32_t s = 0;
      for (int t = 0; t < n; t++) s += lg[t][m];
      for (int t = 0; t < n; t++) { int v = (int)floorf((lg[t][m] - (float)s / n) / 32.f + .5f); a[t * MINI_MEL + m] = v < -127 ? -127 : v > 127 ? 127 : v; }
    }
    int8_t *x = a, *y = b;
    int t = MINI_T;
    for (int li = 0; li < MINI_NL; li++) {
      const MiniLapis &l = MINI_L[li];
      int u = (t + l.s - 1) / l.s, h = l.k >> 1;
      for (int i = 0; i < u; i++) for (int c = 0; c < l.b; c++) {
        int32_t s = l.o[c];
        const int8_t *w = l.w + (l.j ? c * l.k : c * l.a * l.k);
        for (int k = 0; k < l.k; k++) {
          int q = i * l.s + k - h;
          if (q < 0 || q >= t) continue;
          if (l.j) s += w[k] * x[q * l.a + c];
          else { const int8_t *z = x + q * l.a, *v = w + k; for (int d = 0; d < l.a; d++, v += l.k) s += *v * z[d]; }
        }
        int32_t r = (int32_t)(((int64_t)s * l.m[c] + (1 << 23)) >> 24);
        y[i * l.b + c] = r < 0 ? 0 : r > 127 ? 127 : r;
      }
      int8_t *z = x; x = y; y = z;
      t = u;
    }
    int d = MINI_L[MINI_NL - 1].b, j = 0;
    int32_t jml[160] = {0};
    for (int i = 0; i < t; i++) for (int c = 0; c < d; c++) jml[c] += x[i * d + c];
    float mx = -1e9f, z = 0;
    for (int k = 0; k < MINI_KELAS; k++) { int32_t s = mfo[k]; for (int c = 0; c < d; c++) s += mfw[k * d + c] * jml[c]; p[k] = s * MINI_SKALA; if (p[k] > mx) { mx = p[k]; j = k; } }
    for (int k = 0; k < MINI_KELAS; k++) z += p[k] = expf(p[k] - mx);
    for (int k = 0; k < MINI_KELAS; k++) p[k] /= z;
    return j;
  }
};
