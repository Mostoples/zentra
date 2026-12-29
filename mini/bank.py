# Bank jawaban Tara untuk jam tanpa internet: teks tetap + suara Piper, ADPCM IMA 4 bit 16 kHz.
# server/.venv/Scripts/python mini/bank.py -> perangkat/zentra_teman/bank.cpp, bank.h
import os,sys,numpy as np
from piper import PiperVoice,SynthesisConfig
sys.path.insert(0,'mini');from kalimat import KELAS
R='perangkat/zentra_teman/'
# nama: (kalimat, pertanyaan yang ditunggu, aksi, nomor bantuan)
J={
'sapa':(['Halo! Aku Tara.','Bagaimana perasaanmu hari ini?'],'cerita','',''),
'salam':(['Hai! Senang bertemu lagi.','Bagaimana perasaanmu hari ini?'],'cerita','',''),
'kabar':(['Aku lihat nadimu dulu, ya.'],'','nadi',''),
'nadi_normal':(['Nadimu ada di layar.','Itu masih dalam rentang istirahat umum, enam puluh sampai seratus.'],'','',''),
'nadi_tinggi':(['Nadimu ada di layar, dan di atas rentang istirahat umum.','Kalau kamu baru bergerak atau sedang cemas, itu wajar. Duduk dulu, nanti kita lihat lagi.','Kalau tetap tinggi saat istirahat, atau disertai nyeri dada, sesak, atau pusing berat, segera cari pertolongan.'],'','',''),
'nadi_rendah':(['Nadimu ada di layar, dan di bawah enam puluh.','Pada orang yang rajin olahraga, itu bisa wajar. Kalau disertai pusing atau lemas, periksakan, ya.'],'','',''),
'nadi_kosong':(['Aku belum menerima nadimu. Pasang jam dengan tali yang pas, lalu duduk tenang sekitar setengah menit.'],'','',''),
'tidur':(['Remaja butuh tidur delapan sampai sepuluh jam.','Coba redupkan layar satu jam sebelum tidur, dan hindari kopi sejak sore.','Mau kuantar bernapas pelan supaya lebih mudah mengantuk?'],'napas','',''),
'stres':(['Aku dengar, itu pasti tidak enak.','Coba tulis satu hal yang paling berat, lalu satu langkah kecil yang bisa kamu lakukan hari ini.','Mau bernapas bersamaku satu menit?'],'napas','',''),
'sedih':(['Aku ikut sedih mendengarnya. Perasaanmu itu wajar.','Coba cerita ke orang yang kamu percaya hari ini.','Kalau terasa terlalu berat, telepon 119 ekstensi 8, gratis. Mau bernapas bersamaku?'],'napas','',''),
'napas':(['Baik. Duduk nyaman, lemaskan bahu.','Tarik napas empat hitungan, lalu lepaskan enam hitungan. Ikuti gerak di layar.'],'','napas',''),
'kepala':(['Pusing sering muncul karena kurang minum, kurang tidur, atau terlambat makan.','Coba minum segelas air, duduk di tempat teduh, dan istirahatkan mata dari layar.','Kalau sakitnya sangat hebat dan mendadak, habis terbentur, atau disertai leher kaku atau demam tinggi, segera ke dokter.'],'','',''),
'perut':(['Kalau perut tidak nyaman, minum air sedikit demi sedikit, dan pilih makanan yang lembut dulu.','Segera periksa bila ada darah, nyeri hebat di satu titik, atau kamu tidak bisa minum sama sekali.'],'','',''),
'pegal':(['Tubuhmu minta jeda.','Berdiri sebentar, putar bahu ke belakang lima kali, lalu lihat jauh ke luar selama dua puluh detik.'],'','',''),
'gerak':(['Anjurannya sekitar enam puluh menit bergerak setiap hari, dan boleh dicicil.','Mulai dari yang ringan: jalan kaki atau peregangan sepuluh menit.'],'','',''),
'makan':(['Ikuti isi piringku: setengah piring sayur dan buah, sisanya nasi dan lauk.','Air putih sekitar delapan gelas sehari.'],'','',''),
'siapa':(['Aku Tara, teman ZENTRA di jam ini. Aku program komputer, bukan manusia dan bukan dokter.','Kamu bisa bilang: aku pusing, aku susah tidur, aku cemas, atau cek nadi.'],'','',''),
'makasih':(['Sama-sama. Senang bisa menemanimu.'],'','',''),
'pamit':(['Baik. Jaga dirimu, dan minum air putih, ya. Sampai nanti.'],'','tidur',''),
'ya':(['Aku mendengarkan. Apa yang kamu rasakan?'],'cerita','',''),
'tidak':(['Tidak apa-apa. Aku tetap di sini kalau kamu mau cerita.'],'','',''),
'jiwa':(['Terima kasih sudah cerita. Aku ingin kamu aman sekarang.','Kalau kamu dalam bahaya saat ini, hubungi 119, atau minta orang di dekatmu menemanimu sekarang juga.','Kamu juga bisa menelepon 119 ekstensi 8. Itu layanan dukungan jiwa dari Kementerian Kesehatan, gratis.','Apakah ada orang dewasa yang kamu percaya di dekatmu sekarang?'],'aman','','119 ekstensi 8'),
'medis':(['Itu bisa jadi keadaan darurat. Hentikan dulu kegiatanmu, dan jangan sendirian.','Hubungi 119 atau pergi ke IGD terdekat sekarang. Minta orang di dekatmu membantu.'],'aman','','119'),
'aman':(['Terima kasih sudah berani cerita. Itu bukan salahmu.','Kalau kamu dalam bahaya sekarang, pergi ke tempat yang aman dan hubungi 110 atau 119.','Untuk pendampingan, kamu bisa menelepon SAPA 129.','Apakah ada orang dewasa yang kamu percaya di dekatmu sekarang?'],'aman','','129'),
'aman_ya':(['Bagus. Datangi atau telepon sekarang, dan katakan bahwa kamu butuh ditemani.'],'','',''),
'aman_tidak':(['Kalau begitu, telepon 119 sekarang, ya. Kamu tidak perlu menghadapinya sendiri.'],'aman','','119'),
'lain':(['Maaf, aku belum paham. Coba kalimat pendek, misalnya: aku pusing, atau aku cemas.','Kalau ini mendesak atau kamu merasa tidak aman, hubungi 119.'],'cerita','',''),
}
UCAP=[(' 119 ekstensi 8',' satu satu sembilan, ekstensi delapan'),('119','satu satu sembilan'),('110','satu satu nol'),('SAPA 129','sapa, satu dua sembilan'),('129','satu dua sembilan'),('IGD','i ge de'),('ZENTRA','Zentra')]
LK=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767];LI=[-1,-1,-1,-1,2,4,6,8]
def adpcm(x):      # nibble rendah dulu
    p=i=0;o=bytearray();h=0
    for n,s in enumerate(x):
        d=int(s)-p;st=LK[i];c=8 if d<0 else 0;d=abs(d);v=st>>3
        if d>=st:c|=4;d-=st;v+=st
        if d>=st>>1:c|=2;d-=st>>1;v+=st>>1
        if d>=st>>2:c|=1;v+=st>>2
        p=max(-32768,min(32767,p-v if c&8 else p+v));i=max(0,min(88,i+LI[c&7]))
        if n&1:o.append(h|c<<4)
        else:h=c
    return bytes(o)
if __name__=='__main__':
    V=PiperVoice.load('server/model/id_ID-news_tts-medium.onnx');K=[];B=bytearray();S=[]
    for n,(s,t,a,k) in J.items():
        for x in s:
            if x in K:continue
            u=x
            for f,g in UCAP:u=u.replace(f,g)
            y=np.concatenate([c.audio_float_array for c in V.synthesize(u,SynthesisConfig(length_scale=1.04))]);m=int(len(y)*16000/V.config.sample_rate);y=np.interp(np.linspace(0,len(y)-1,m),np.arange(len(y)),y);y=(y/abs(y).max()*.85*32767).astype('<i2');y=y[:len(y)//8*8];b=adpcm(y);S.append((x,len(B),len(b)));K.append(x);B+=b
    B+=b'\0'*(-len(B)%4);w=np.frombuffer(bytes(B),'<u4');print('kalimat',len(K),'detik',round(len(B)*2/16000),'byte',len(B))
    N=list(J);T=['','cerita','napas','aman'];A=['','napas','tidur','nadi'];M=max(len(v[0]) for v in J.values())
    open(R+'bank.h','w',encoding='utf8').write('// Dibuat oleh mini/bank.py. Jangan disunting.\n#pragma once\n#include <stdint.h>\nstruct BankKalimat { const char *teks; uint32_t awal, byte; };\nstruct BankJawab { uint8_t n; uint8_t k[%d]; uint8_t tanya, aksi; const char *telp; };\nenum BankTanya { T_KOSONG, T_CERITA, T_NAPAS, T_AMAN };\nenum BankAksi { A_KOSONG, A_NAPAS, A_TIDUR, A_NADI };\nenum BankNama { %s };\nextern const BankKalimat BANK_K[];\nextern const BankJawab BANK_J[];\nextern const uint32_t BANK_S[];\n// urutan kelas Tara Mini -> jawaban; -1 = nadi, dipilih dari angka sensor\nstatic const int8_t KELAS_J[] = {%s};\n'%(M,', '.join('J_'+n.upper() for n in N),', '.join('-1' if k=='nadi' else 'J_'+k.upper() for k in KELAS)))
    with open(R+'bank.cpp','w',encoding='utf8') as f:
        f.write('// Dibuat oleh mini/bank.py. Jangan disunting. Suara: Piper id_ID-news_tts-medium (nonkomersial).\n#include "bank.h"\nconst BankKalimat BANK_K[] = {\n'+''.join(f'  {{"{x}", {a}, {l}}},\n' for x,a,l in S)+'};\nconst BankJawab BANK_J[] = {\n'+''.join('  {%d, {%s}, %d, %d, "%s"},  // %s\n'%(len(v[0]),', '.join(str(K.index(x)) for x in v[0]),T.index(v[1]),A.index(v[2]),v[3],n) for n,v in J.items())+'};\nconst uint32_t BANK_S[] = {\n')
        for i in range(0,len(w),64):f.write(','.join(map(str,w[i:i+64].tolist()))+',\n')
        f.write('};\n')
