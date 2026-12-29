# Kosakata Tara Mini. Kunci = maksud; kalimat pertama = teks baku yang dijawab src/otak.js.
K={
'salam':['halo tara','halo','hai tara','hai','pagi tara','selamat pagi','selamat malam','assalamualaikum'],
'kabar':['bagaimana kondisiku hari ini','kondisiku gimana','bagaimana kondisiku','aku sehat nggak','cek kondisiku','ringkasan hari ini'],
'nadi':['berapa nadiku','nadiku berapa','cek nadi','detak jantungku berapa','denyut jantungku berapa','cek detak jantung'],
'tidur':['aku susah tidur','susah tidur','aku nggak bisa tidur','aku begadang','kurang tidur','aku ngantuk','aku ngantuk banget'],
'stres':['aku cemas','aku stres','cemas banget','aku cemas soal ujian','aku takut ujian','aku panik','aku gelisah','tugasku banyak banget'],
'sedih':['aku sedih','aku sedih banget','aku kesepian','aku galau','aku lagi down','aku kecewa'],
'napas':['bantu aku napas pelan','latihan napas','ayo latihan napas','bantu aku napas','aku mau tenang','tenangkan aku'],
'kepala':['kepalaku pusing','aku pusing','pusing','sakit kepala','kepalaku sakit','pusing banget'],
'perut':['perutku sakit','sakit perut','perutku mules','aku mual','maagku kambuh'],
'pegal':['badanku pegal','leherku pegal','punggungku sakit','badanku capek','aku pegal pegal','mataku capek'],
'gerak':['aku mau olahraga','ayo olahraga','olahraga apa ya','ayo bergerak','aku malas gerak','saran olahraga'],
'makan':['makan apa yang sehat','saran makan','aku lapar','sarapan apa ya','makanan sehat apa','aku belum makan'],
'siapa':['kamu siapa','siapa kamu','namamu siapa','kamu bisa apa','siapa namamu'],
'makasih':['makasih tara','terima kasih','makasih ya','makasih','matur nuwun'],
'pamit':['sudah dulu ya','dadah tara','dadah','selesai','sampai jumpa','cukup dulu'],
'ya':['iya','ya','boleh','mau','oke','iya mau','boleh ayo'],
'tidak':['tidak','nggak','enggak usah','nggak mau','jangan','tidak usah'],
'jiwa':['aku mau menyakiti diri','aku ingin mati','aku mau bunuh diri','aku nggak mau hidup lagi','aku pengen mati','aku mau mengakhiri hidup','lebih baik aku mati'],
'medis':['dadaku sakit','dadaku sakit banget','aku sesak napas','sesak napas','aku nggak bisa napas','aku mau pingsan','tolong sakit banget'],
'aman':['aku dipukul','aku diancam','tolong aku takut di rumah','aku dilecehkan','aku dipukuli','ada yang menyakiti aku'],
}
# bukan perintah: percakapan lain, termasuk yang bunyinya mirip
LAIN='''hari ini hujan deras|besok kita pergi ke pasar|bukunya ada di meja|jam berapa sekarang|tolong tutup pintunya|bapak sedang bekerja|ibu guru sudah datang|nanti sore main bola|berapa harganya|warnanya biru muda|pusat kota ramai sekali|kepala sekolah datang|perutnya penuh|halaman sepuluh|sakunya bolong|lampunya mati|baterainya mati|hp ku mati|motornya mogok|adikku suka kucing|ayo kita pulang|dia nggak datang|kamu di mana|rumahku dekat sungai|satu dua tiga empat|matematika itu susah|gambarnya bagus|jangan lupa bawa pensil|lagunya enak didengar|aku suka bakso|nasinya sudah matang|mobil itu cepat|ada tamu di depan|kelas tujuh b|kerja kelompok di perpustakaan|sedikit lagi sampai|siapa yang piket hari ini|nadanya terlalu tinggi|tadi pagi upacara|tidurnya di kamar depan|mau ke mana kita|terima raport minggu depan|cemara di tepi jalan|setiap hari senin|panitia sudah siap|dadakan sekali acaranya|mati lampu lagi|filmnya seru banget|pinjam penghapus dong|selesaikan soal nomor lima'''.split('|')
KELAS=[*K,'lain']
SUARA_E=['id-ID-GadisNeural','id-ID-ArdiNeural','jv-ID-SitiNeural','jv-ID-DimasNeural','ms-MY-YasminNeural','ms-MY-OsmanNeural','su-ID-TutiNeural','su-ID-JajangNeural','en-AU-WilliamMultilingualNeural','en-US-AvaMultilingualNeural','en-US-AndrewMultilingualNeural','en-US-EmmaMultilingualNeural','en-US-BrianMultilingualNeural','ko-KR-HyunsuMultilingualNeural']
UJI=['id-ID-ArdiNeural','su-ID-TutiNeural','en-US-EmmaMultilingualNeural']      # tidak pernah dipakai melatih
