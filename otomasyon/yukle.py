"""Siradaki videolari YouTube'a yukler. Yayin saatini YouTube'un kendisi uygular (publishAt)."""
import json, os, sys, datetime as dt, tempfile, urllib.request, urllib.parse, urllib.error, subprocess, pathlib
D = pathlib.Path(__file__).parent
API = os.environ.get('YT_API', 'https://www.googleapis.com'); TOK = os.environ.get('YT_TOK', 'https://oauth2.googleapis.com/token')
RAW = os.environ.get('YT_RAW', 'https://raw.githubusercontent.com/pocketfate-videos/pocketfate/main/')
DEV = os.environ.get('GITHUB_ACTIONS') != 'true'

def istek(req, ne):
    try:
        return urllib.request.urlopen(req, timeout=600)
    except urllib.error.HTTPError as e:
        sys.exit(f'{ne} basarisiz ({e.code}): {e.read().decode(errors="replace")[:600]}')

def token():
    eks = [k for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN') if not os.environ.get(k)]
    if eks: sys.exit('Eksik anahtar: ' + ', '.join(eks))
    d = urllib.parse.urlencode({'client_id': os.environ['YT_CLIENT_ID'].strip(), 'client_secret': os.environ['YT_CLIENT_SECRET'].strip(), 'refresh_token': os.environ['YT_REFRESH_TOKEN'].strip(), 'grant_type': 'refresh_token'}).encode()
    return json.load(istek(urllib.request.Request(TOK, d), 'Google girisi'))['access_token']

def kaydet(st):
    (D / 'yuklenen.json').write_text(json.dumps(st, ensure_ascii=False, indent=1) + '\n')
    if DEV: return
    subprocess.run('git config user.name otomasyon && git config user.email otomasyon@users.noreply.github.com && git add otomasyon/yuklenen.json && git commit -qm "Yuklenen videolar" && git pull -q --rebase && git push -q', shell=True, check=True)

def main():
    st = json.loads((D / 'yuklenen.json').read_text()); now = dt.datetime.now(dt.timezone.utc); is_ = []
    for v in json.loads((D / 'sira.json').read_text()):
        t = dt.datetime.fromisoformat(v['yayin'])
        assert t.tzinfo and v['baslik'] and len(v['baslik']) <= 100 and not set('<>') & set(v['baslik'] + v['aciklama'])
        if v['dosya'] in st: continue
        if t < now + dt.timedelta(minutes=10): print('Saati gecmis, atlandi:', v['baslik']); continue
        is_.append((v, t))
    if not is_: print('Yuklenecek video yok.'); return
    tok = token(); H = {'Authorization': 'Bearer ' + tok}
    for v, t in is_:
        with tempfile.NamedTemporaryFile(suffix='.mp4') as f:
            with urllib.request.urlopen(RAW + urllib.parse.quote(v['dosya']), timeout=600) as r:
                while b := r.read(1 << 20): f.write(b)
            f.flush(); n = os.path.getsize(f.name)
            body = {'snippet': {'title': v['baslik'], 'description': v['aciklama'], 'tags': v.get('etiket', []), 'categoryId': '24'},
                    'status': {'privacyStatus': 'private', 'publishAt': t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'selfDeclaredMadeForKids': False}}
            r = istek(urllib.request.Request(API + '/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', json.dumps(body).encode(),
                {**H, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(n)}), 'Yukleme baslatma')
            f.seek(0); rq = urllib.request.Request(r.headers['Location'], f, {**H, 'Content-Type': 'video/mp4', 'Content-Length': str(n)}, method='PUT')
            o = json.load(istek(rq, 'Yukleme'))
        st[v['dosya']] = {'id': o['id'], 'yayin': v['yayin'], 'durum': o.get('status', {})}; kaydet(st)
        print('YUKLENDI', v['baslik'], 'https://youtu.be/' + o['id'], '->', v['yayin'], o.get('status', {}).get('privacyStatus'), o.get('status', {}).get('publishAt'), flush=True)
main()
