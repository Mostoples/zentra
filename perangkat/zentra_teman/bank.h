// Dibuat oleh mini/bank.py. Jangan disunting.
#pragma once
#include <stdint.h>
struct BankKalimat { const char *teks; uint32_t awal, byte; };
struct BankJawab { uint8_t n; uint8_t k[4]; uint8_t tanya, aksi; const char *telp; };
enum BankTanya { T_KOSONG, T_CERITA, T_NAPAS, T_AMAN };
enum BankAksi { A_KOSONG, A_NAPAS, A_TIDUR, A_NADI };
enum BankNama { J_SAPA, J_SALAM, J_KABAR, J_NADI_NORMAL, J_NADI_TINGGI, J_NADI_RENDAH, J_NADI_KOSONG, J_TIDUR, J_STRES, J_SEDIH, J_NAPAS, J_KEPALA, J_PERUT, J_PEGAL, J_GERAK, J_MAKAN, J_SIAPA, J_MAKASIH, J_PAMIT, J_YA, J_TIDAK, J_JIWA, J_MEDIS, J_AMAN, J_AMAN_YA, J_AMAN_TIDAK, J_LAIN };
extern const BankKalimat BANK_K[];
extern const BankJawab BANK_J[];
extern const uint32_t BANK_S[];
// urutan kelas Tara Mini -> jawaban; -1 = nadi, dipilih dari angka sensor
static const int8_t KELAS_J[] = {J_SALAM, J_KABAR, -1, J_TIDUR, J_STRES, J_SEDIH, J_NAPAS, J_KEPALA, J_PERUT, J_PEGAL, J_GERAK, J_MAKAN, J_SIAPA, J_MAKASIH, J_PAMIT, J_YA, J_TIDAK, J_JIWA, J_MEDIS, J_AMAN, J_LAIN};
