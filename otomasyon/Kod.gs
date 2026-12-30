// PocketFate otomatik yukleyici. Siradaki videolari yukler, yayin saatini YouTube uygular.
const KANAL = 'UC2LLHv8fOr5TmjDlVlGplgw';
const RAW = 'https://raw.githubusercontent.com/pocketfate-videos/pocketfate/main/';
const PARCA = 8 * 1024 * 1024;

function kur() {
  const ad = kanalKontrol();
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('yukle').timeBased().everyMinutes(10).create();
  console.log('KURULDU: ' + ad + ' icin 10 dakikada bir sirayi kontrol eder.');
  yukle();
}

function api(url, o) {
  o = o || {};
  o.headers = Object.assign({ Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, o.headers || {});
  o.muteHttpExceptions = true; o.followRedirects = false;
  return UrlFetchApp.fetch(url, o);
}

function kanalKontrol() {
  const r = api('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true');
  if (r.getResponseCode() !== 200) throw new Error('Kanal okunamadi: ' + r.getContentText().slice(0, 500));
  const k = (JSON.parse(r.getContentText()).items || [])[0];
  if (!k || k.id !== KANAL) throw new Error('YANLIS KANAL: ' + (k ? k.snippet.title : 'yok') + '. Izin verirken PocketFate secilmeli.');
  return k.snippet.title;
}

function yukle() {
  const kilit = LockService.getScriptLock();
  if (!kilit.tryLock(1000)) return;
  try {
    const bas = Date.now(), P = PropertiesService.getScriptProperties();
    const sira = JSON.parse(UrlFetchApp.fetch(RAW + 'otomasyon/sira.json?t=' + bas).getContentText());
    const is_ = sira.filter(v => !P.getProperty(v.dosya) && new Date(v.yayin).getTime() > bas + 10 * 60000);
    if (!is_.length) { console.log('Sirada yeni video yok.'); return; }
    kanalKontrol();
    for (const v of is_) {
      if (Date.now() - bas > 150000) break;
      P.setProperty(v.dosya, 'yukleniyor'); // yarida kalirsa ikinci kez yuklenmesin
      const o = gonder(v);
      P.setProperty(v.dosya, o.id);
      console.log('YUKLENDI: ' + v.baslik + ' https://youtu.be/' + o.id + ' yayin ' + v.yayin + ' durum ' + JSON.stringify(o.status));
    }
  } finally { kilit.releaseLock(); }
}

function parca(url, a, b) {
  const r = UrlFetchApp.fetch(url, { headers: { Range: 'bytes=' + a + '-' + b }, muteHttpExceptions: true });
  if (r.getResponseCode() !== 206) throw new Error('Video okunamadi: ' + r.getResponseCode());
  const h = r.getAllHeaders(), c = h['Content-Range'] || h['content-range'];
  return { veri: r.getContent(), toplam: Number(String(c).split('/')[1]) };
}

function gonder(v) {
  const url = RAW + encodeURI(v.dosya);
  let p = parca(url, 0, PARCA - 1); const n = p.toplam;
  const r = api('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', {
    method: 'post', contentType: 'application/json; charset=UTF-8',
    headers: { 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': String(n) },
    payload: JSON.stringify({
      snippet: { title: v.baslik, description: v.aciklama, tags: v.etiket || [], categoryId: '24' },
      status: { privacyStatus: 'private', publishAt: new Date(v.yayin).toISOString(), selfDeclaredMadeForKids: false }
    })
  });
  const h = r.getAllHeaders(), yer = h['Location'] || h['location'];
  if (r.getResponseCode() !== 200 || !yer) throw new Error('Yukleme baslamadi: ' + r.getContentText().slice(0, 500));
  for (let a = 0; a < n;) {
    if (a) p = parca(url, a, Math.min(a + PARCA, n) - 1);
    const son = a + p.veri.length - 1;
    const c = api(yer, { method: 'put', contentType: 'video/mp4', headers: { 'Content-Range': 'bytes ' + a + '-' + son + '/' + n }, payload: p.veri });
    const k = c.getResponseCode();
    if (k === 200 || k === 201) return JSON.parse(c.getContentText());
    if (k !== 308) throw new Error('Yukleme durdu (' + k + '): ' + c.getContentText().slice(0, 500));
    a = son + 1;
  }
  throw new Error('Yukleme bitmedi');
}
