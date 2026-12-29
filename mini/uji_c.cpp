// Uji kecocokan mini.h dengan acuan Python: lihat mini/uji_sama.mjs
#include <cstdio>
#include <cstdlib>
#include "../perangkat/zentra_teman/mini.h"
static Mini M;
int main(int c, char **v) {
  M.siap();
  for (int i = 1; i < c; i++) {
    FILE *f = fopen(v[i], "rb"); static int16_t x[160000]; int n = fread(x, 2, 160000, f); fclose(f);
    M.mulai(); M.suara(x, n); int k = M.tebak(); printf("%d", k); for (int j = 0; j < MINI_KELAS; j++) printf(" %.5f", M.p[j]); printf("\n");
  }
}
