# Kaldigi yerden devam: kutuphaneyi gunceller, karakterleri gosterir, videoyu uretir
from IPython.display import display,Image,Video
for f in sorted(glob.glob(K+'/out/kahraman_*.png')): display(Image(f,width=230))
P.terminate(); P.wait()
sh(f'{sys.executable} -m pip install -q -U protobuf')
sh(f'cd {C} && {sys.executable} -c "import sys; sys.path.insert(0,\'custom_nodes/ComfyUI-GGUF\'); import google.protobuf as p; print(p.__version__); from transformers.utils import sentencepiece_model_pb2; print(\'tamam\')" 2>&1 | tail -3')
def basla():
    global P
    P=subprocess.Popen([sys.executable,'main.py','--listen','127.0.0.1','--port','8188','--disable-auto-launch','--cache-none','--output-directory',K+'/out'],cwd=C,stdout=open(K+'/comfy2.log','w'),stderr=subprocess.STDOUT)
    for _ in range(120):
        try: get('/system_stats'); return
        except Exception:
            time.sleep(2)
            if P.poll() is not None: raise RuntimeError(open(K+'/comfy2.log').read()[-2500:])
basla(); shutil.copy(sorted(glob.glob(K+'/out/kahraman_11*.png'))[0],C+'/input/hero.png'); t1=time.time()
try: run(vid('hero.png',7),'video')
except BaseException as e: print(str(e)[:2500]); print(open(K+'/comfy2.log').read()[-2500:])
else:
    v=sorted(glob.glob(K+'/out/deneme*.mp4'))[-1]
    sh(f'cp "{v}" {K}/deneme.mp4; ffmpeg -y -v error -i {C}/input/orig.mp4 -i {K}/deneme.mp4 -filter_complex hstack -pix_fmt yuv420p {K}/karsilastirma.mp4; ffmpeg -y -v error -i {K}/karsilastirma.mp4 -vf "fps=2,scale=480:-1,tile=2x5" -frames:v 1 {K}/ozet.jpg')
    print('VIDEO SURESI',round((time.time()-t1)/60,1),'dakika'); display(Video(K+'/karsilastirma.mp4',embed=True,width=900)); display(Image(K+'/ozet.jpg'))
