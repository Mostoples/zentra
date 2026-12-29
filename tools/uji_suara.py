"""Uji ujung ke ujung server Teman dengan "pengguna" bersuara sintetis, dikirim waktu nyata seperti jam (blok 20 ms).
server/.venv/Scripts/python tools/uji_suara.py   (server/teman.py harus berjalan). Memakai edge-tts, hanya untuk kalimat uji."""
import asyncio,json,sys,time,subprocess,numpy as np,aiohttp,edge_tts
sys.stdout.reconfigure(encoding='utf8')
async def suara(s,v='id-ID-ArdiNeural'):
    b=b''.join([c['data'] async for c in edge_tts.Communicate(s,v).stream() if c['type']=='audio'])
    return subprocess.run(['ffmpeg','-loglevel','error','-i','pipe:0','-f','s16le','-ac','1','-ar','16000','pipe:1'],input=b,capture_output=True).stdout
async def main():
    U=['Halo, bagaimana kondisiku hari ini?','Aku susah tidur, kepikiran ujian terus.','Boleh, ayo.','Aku mau cerita, belakangan ini kepalaku sering pusing.','Dadaku sakit banget, aku susah napas.']
    A=[await suara(u) for u in U];rng=np.random.default_rng(1)
    async with aiohttp.ClientSession() as c, c.ws_connect('http://localhost:8765/ws') as w:
        st={'s':'','t':0,'audio':0,'putus':0};q=[]
        async def terima():
            async for m in w:
                if m.type==aiohttp.WSMsgType.BINARY:st['audio']+=len(m.data)/32000;st['a1']=st.get('a1') or time.time();continue
                j=json.loads(m.data)
                if j['t']=='status':st['s']=j['s'];st['t']=time.time()
                elif j['t']=='putus':st['putus']=time.time()
                if j['t'] in('kamu','zentra','waktu','aksi','kartu','halo','galat','putus'):print('   ',j)
        rx=asyncio.create_task(terima())
        async def bicara(b,sampai=None):     # b lalu hening berderau pelan
            t=time.time();i=0
            while True:
                x=b[i:i+640]
                if len(x)<640:
                    if sampai and sampai():return
                    x=(rng.normal(0,25,320)).astype('<i2').tobytes()
                    if not sampai:return
                await w.send_bytes(x);i+=640;await asyncio.sleep(max(0,t+i/32000-time.time()))
        r={'nama':'Dara','usia':14,'budaya':'jawa','hr':72,'level':1,'geser':['sleep'],'hari':28,'kini':{'rhr':72,'sleep':5.5,'act':20,'calm':3},'biasa':{'rhr':66,'sleep':8,'act':45,'calm':4}}
        await w.send_json({'t':'halo','aec':True,'r':r});await w.send_json({'t':'mulai','sapa':True})
        ok=lambda:st['s']=='dengar' and time.time()-st['t']>.4
        await bicara(b'',ok)
        for u,a in zip(U,A):
            print('>>',u);st['s']='';await bicara(a);t=time.time();st['a1']=0
            await bicara(b'',lambda:st['a1']);print('    akhir berkas suara -> suara jawaban: %.2f dtk'%(st['a1']-t));await bicara(b'',ok)
        print('>> uji menyela');await w.send_json({'t':'teks','teks':'aku sedih'});await bicara(b'',lambda:st['s']=='bicara');await asyncio.sleep(1);t=time.time();st['putus']=0;asyncio.create_task(bicara(A[1]));
        while not st['putus'] and time.time()-t<6:await asyncio.sleep(.02)
        print('    berhenti setelah %.2f dtk'%(st['putus']-t) if st['putus'] else '    GAGAL menyela');await asyncio.sleep(6);rx.cancel()
asyncio.run(main())
