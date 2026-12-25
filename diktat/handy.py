"""Handy als Mikrofon: Das Telefon nimmt auf, der Rechner erkennt und fügt ein.

LocalScribe öffnet dafür einen kleinen Webserver im eigenen Netz. Das Telefon ruft die Seite über einen QR-Code auf,
nimmt im Browser auf und schickt den Ton nach dem Stopp an den Rechner. Erkannt wird wie bei jedem Diktat lokal;
der Ton verlässt das eigene Netz nicht und wird nicht gespeichert. Nimmt der Rechner eine Aufnahme nicht an (Netz weg,
Sprachmodell lädt), bleibt sie im Arbeitsspeicher der Seite und geht hinaus, sobald er wieder antwortet.

Browser geben das Mikrofon nur auf verschlüsselten Seiten frei. Der Server erzeugt sich deshalb beim ersten Start
ein eigenes Zertifikat; das Telefon zeigt dafür einmal eine Warnung, die man bestätigt. Ohne das geheime Kürzel
aus dem QR-Code nimmt der Server nichts an.
"""
import collections
import datetime
import hmac
import io
import ipaddress
import json
import logging
import socket
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

from . import config

log = logging.getLogger("diktat")
PORT = 8765
RATE = 16000
LIMIT = RATE * 2 * 60 * 15          # höchstens 15 Minuten je Sendung (16 kHz, 16 Bit, mono); die Seite teilt vorher


class Later(str):
    """Ablehnung, die sich von selbst erledigt: Das Telefon behält die Aufnahme und versucht es wieder."""


def addresses():
    """IPv4-Adressen dieses Rechners im lokalen Netz, die wahrscheinlichste zuerst."""
    found = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))                     # sendet nichts; verrät nur die Adresse des Standardwegs
            found.append(s.getsockname()[0])
    except OSError:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if ip not in found:
                found.append(ip)
    except OSError:
        pass
    return [ip for ip in found if not ip.startswith(("127.", "169.254."))]


def _certificate(folder: Path, ips):
    """Eigenes Zertifikat für die Adressen dieses Rechners; neu, wenn sich die Adressen geändert haben."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    folder.mkdir(parents=True, exist_ok=True)
    cert, key, note = folder / "cert.pem", folder / "key.pem", folder / "adressen.json"
    try:
        if cert.exists() and key.exists() and json.loads(note.read_text()) == sorted(ips):
            return cert, key
    except Exception:
        pass
    private = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "LocalScribe")])
    now = datetime.datetime.now(datetime.timezone.utc)
    names = [x509.DNSName("localhost")] + [x509.IPAddress(ipaddress.ip_address(ip)) for ip in ips]
    made = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(private.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(days=1)).not_valid_after(now + datetime.timedelta(days=397))
            .add_extension(x509.SubjectAlternativeName(names), critical=False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .sign(private, hashes.SHA256()))
    key.write_bytes(private.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                          serialization.NoEncryption()))
    cert.write_bytes(made.public_bytes(serialization.Encoding.PEM))
    note.write_text(json.dumps(sorted(ips)))
    return cert, key


def qr_png(text: str, scale: int = 7) -> bytes:
    import segno
    out = io.BytesIO()
    segno.make(text, error="m").save(out, kind="png", scale=scale, border=2)
    return out.getvalue()


def decode(body: bytes):
    """Rohton vom Telefon (16 kHz, 16 Bit, mono) als Fließkomma zwischen -1 und 1."""
    return np.frombuffer(body[: len(body) // 2 * 2], dtype="<i2").astype(np.float32) / 32768


PAGE = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>LocalScribe Mikrofon</title><style>
html,body{height:100%;margin:0;background:#0e1116;color:#e8eaed;font:17px/1.4 system-ui,sans-serif}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px;padding:24px;box-sizing:border-box;text-align:center}
#b{width:210px;height:210px;border-radius:50%;border:0;background:#2f6fed;color:#fff;font:600 21px system-ui;
 -webkit-tap-highlight-color:transparent;touch-action:manipulation}
#b.on{background:#d93025;animation:p 1.2s infinite}#b:disabled{background:#444}
@keyframes p{50%{box-shadow:0 0 0 18px rgba(217,48,37,.25)}}
#x{background:none;border:1px solid #444;border-radius:20px;color:#9aa0a6;font:15px system-ui;padding:9px 18px;visibility:hidden}
#s{min-height:4.2em;max-width:22em}#t{font-variant-numeric:tabular-nums;color:#9aa0a6}small{color:#9aa0a6;max-width:24em}
</style></head><body>
<div><b>LocalScribe</b><br><small>Dieses Telefon ist das Mikrofon. Der Text erscheint am Rechner.</small></div>
<button id="b">Aufnehmen</button><div id="t">0:00</div><div id="s">Tippen, sprechen, noch einmal tippen.</div>
<button id="x">Aufnahme verwerfen</button>
<script>
const K=new URLSearchParams(location.search).get("k"),$=i=>document.getElementById(i),b=$("b"),s=$("s"),t=$("t"),x=$("x");
const RATE=16000,FULL=RATE*60*14,HARD=FULL+RATE*45;   // nach 14 Minuten in der nächsten Sprechpause teilen
let ctx,src,node,stream,on=false,tick,lock=null,last=0,parts=[],size=0,total=0,at=0,sum=0,cnt=0,made=0,calm=0,loud=0;
let waiting=[],sending=false;                          // fertige Aufnahmen, die der Rechner noch nicht hat
function say(m){s.textContent=m}
function fresh(){parts=[];size=0}
function feed(a){                                      // auf 16 kHz und 16 Bit, gleich beim Aufnehmen: spart Speicher
  const r=ctx.sampleRate/RATE,out=new Int16Array(Math.ceil(a.length/r)+1);let n=0,top=0;
  for(const v of a){
    if(at>=Math.floor((made+1)*r)){out[n++]=Math.max(-1,Math.min(1,sum/Math.max(1,cnt)))*32767;made++;sum=cnt=0}
    sum+=v;cnt++;at++;top=Math.max(top,Math.abs(v))}
  parts.push(out.slice(0,n));size+=n;total+=n;last=Date.now();
  loud=Math.max(top,loud*.999);calm=top<loud*.1?calm+n:0;
  if(size>=HARD||size>=FULL&&calm>=RATE*.3)pack();
}
function pack(){                                       // was aufgenommen ist, zum Senden stellen
  if(!size)return;
  const body=new Int16Array(size);let o=0;for(const p of parts){body.set(p,o);o+=p.length}
  fresh();waiting.push({body:body.buffer,id:Math.random().toString(36).slice(2)+Date.now().toString(36)});send();
}
async function send(){
  if(sending)return;sending=true;
  while(waiting.length){
    const w=waiting[0],stop=new AbortController(),limit=setTimeout(()=>stop.abort(),15000+w.body.byteLength/50);let j;
    if(!on&&!w.tried)say("Sende …");
    try{j=await(await fetch("/audio?k="+encodeURIComponent(K)+"&n="+w.id,{method:"POST",body:w.body,signal:stop.signal})).json()}
    catch(e){j={again:true,error:"Der Rechner ist nicht erreichbar. Läuft LocalScribe, und sind beide im selben WLAN?"}}
    clearTimeout(limit);
    if(j.again&&waiting[0]===w){
      w.tried=true;x.style.visibility="visible";
      if(!on)say(j.error+" Die Aufnahme bleibt hier und wird gesendet, sobald es geht. Seite offen lassen.");
      await new Promise(f=>setTimeout(f,3000));continue}
    if(waiting[0]===w)waiting.shift();
    if(!on&&!waiting.length&&!j.again)say(j.ok?"Gesendet. Der Text erscheint am Rechner.":j.error);
  }
  x.style.visibility="hidden";sending=false;
}
async function start(){
  b.disabled=true;
  try{stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:false,noiseSuppression:false,autoGainControl:true}})}
  catch(e){b.disabled=false;say("Kein Zugriff auf das Mikrofon. Im Browser erlauben und noch einmal tippen.");return}
  ctx=new (window.AudioContext||window.webkitAudioContext)();src=ctx.createMediaStreamSource(stream);
  node=ctx.createScriptProcessor(4096,1,1);fresh();total=at=sum=cnt=made=calm=loud=0;
  node.onaudioprocess=e=>{if(on)feed(e.inputBuffer.getChannelData(0))};
  src.connect(node);node.connect(ctx.destination);on=true;last=Date.now();
  const mine=stream;mine.getTracks().forEach(z=>{z.onended=()=>stop(true);   // Anruf, Sperre oder andere App nimmt das Mikrofon
    z.onmute=()=>setTimeout(()=>{if(z.muted&&stream===mine)stop(true)},1500)});   // ein kurzer Aussetzer beendet nichts
  b.disabled=false;b.className="on";b.textContent="Stopp";t.textContent="0:00";say("Aufnahme läuft …");
  tick=setInterval(()=>{const n=Math.floor(total/RATE);t.textContent=Math.floor(n/60)+":"+String(n%60).padStart(2,"0");
    if(Date.now()-last>(total?2500:8000))stop(true)},250);   // die Uhr zählt nur, was ankommt; ein Headset braucht am Anfang länger
  try{lock=await navigator.wakeLock.request("screen")}catch(e){}
}
async function stop(cut){
  if(!on)return;
  on=false;clearInterval(tick);b.className="";b.textContent="Aufnehmen";
  stream.getTracks().forEach(z=>{z.onended=z.onmute=null;z.stop()});node.disconnect();src.disconnect();ctx.close();
  if(lock){lock.release();lock=null}
  if(!total)return say("Es kam kein Ton an. Mikrofon am Telefon prüfen und noch einmal tippen.");
  pack();
  if(cut===true){while(sending&&!waiting.some(w=>w.tried))await new Promise(f=>setTimeout(f,100));
    if(!on&&!waiting.length)say("Das Telefon hat die Aufnahme unterbrochen. Bis dahin ist alles gesendet. Zum Weitersprechen tippen.")}
}
b.onclick=()=>on?stop():start();
x.onclick=()=>{waiting=[];x.style.visibility="hidden";if(!on)say("Verworfen.")};
addEventListener("beforeunload",e=>{if(on||waiting.length)e.preventDefault()});
if(!navigator.mediaDevices)say("Dieser Browser gibt das Mikrofon hier nicht frei.");
</script></body></html>"""


class Server:
    """Nimmt Aufnahmen vom Telefon an und reicht sie an on_audio(Ton) weiter. on_audio darf ablehnen: mit einem Text
    endgültig, mit Later vorläufig."""

    def __init__(self, on_audio, token: str, port: int = PORT, folder: Path = None):
        self.on_audio, self.token, self.port = on_audio, token, int(port or PORT)
        self.folder = folder or (config.DIR / "handy")
        self.httpd = None
        self.ips = addresses()
        self.taken = collections.deque(maxlen=50)      # Nummern angenommener Aufnahmen: Ging nur die Antwort
        self.taking = threading.Lock()                 # verloren, schickt das Telefon dieselbe noch einmal

    def url(self) -> str:
        ips = addresses() or self.ips                  # jetzt gültig: Ein Laptop wechselt das Netz, ohne neu zu starten
        return f"https://{ips[0] if ips else 'localhost'}:{self.port}/?k={self.token}"

    def take(self, body: bytes, ident: str) -> str:
        """Eine Aufnahme genau einmal weiterreichen. Gibt "" oder den Grund der Ablehnung zurück."""
        with self.taking:
            if ident and ident in self.taken:
                return ""
            refused = self.on_audio(decode(body)) or ""
            if ident and not refused:
                self.taken.append(ident)
            return refused

    def start(self):
        outer = self

        class Handler(BaseHTTPRequestHandler):
            timeout = 60                    # wer sich verbindet und nichts schickt, hält nur seinen eigenen Faden auf

            def setup(self):
                self.request.settimeout(self.timeout)
                self.request.do_handshake()          # hier, nicht beim Annehmen: Dort wartete sonst der ganze Server
                super().setup()

            def log_message(self, *a):
                pass

            def _allowed(self) -> bool:
                given = (parse_qs(urlparse(self.path).query).get("k") or [""])[0]
                return bool(outer.token) and hmac.compare_digest(given.encode(), outer.token.encode())

            def _send(self, code, body: bytes, kind):
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def _json(self, code, **data):
                self._send(code, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

            def do_GET(self):
                if urlparse(self.path).path != "/" or not self._allowed():
                    return self._send(403, "Bitte den QR-Code aus LocalScribe scannen.".encode(), "text/plain; charset=utf-8")
                self._send(200, PAGE.encode(), "text/html; charset=utf-8")

            def _refuse(self, size, code, error):
                """Erst annehmen und verwerfen, dann antworten: Sonst reißt die Verbindung beim Senden ab, und auf dem
                Telefon steht ein Netzfehler statt dieses Satzes."""
                left = min(size, 4 * LIMIT)
                while left > 0 and (part := self.rfile.read(min(left, 1 << 16))):
                    left -= len(part)
                self._json(code, ok=False, error=error)

            def do_POST(self):
                size = int(self.headers.get("Content-Length") or 0)
                if urlparse(self.path).path != "/audio" or not self._allowed():
                    return self._refuse(size, 403, "Nicht erlaubt. Den QR-Code neu scannen.")
                if not 0 < size <= LIMIT:
                    return self._refuse(size, 413, "Aufnahme leer oder länger als 15 Minuten.")
                body = self.rfile.read(size)
                if len(body) < size:
                    return                              # Verbindung mittendrin abgerissen: Das Telefon schickt sie noch einmal
                try:
                    refused = outer.take(body, (parse_qs(urlparse(self.path).query).get("n") or [""])[0])
                except Exception:
                    log.exception("Aufnahme vom Telefon nicht annehmbar")
                    refused = Later("Der Rechner konnte die Aufnahme nicht annehmen.")
                self._json(200, ok=not refused, error=refused, again=isinstance(refused, Later))

        cert, key = _certificate(self.folder, self.ips)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(cert), str(key))
        self.httpd = ThreadingHTTPServer(("0.0.0.0", self.port), Handler)
        self.httpd.daemon_threads = True
        self.httpd.handle_error = lambda *a: log.debug("Verbindung vom Telefon abgebrochen", exc_info=True)
        self.httpd.socket = context.wrap_socket(self.httpd.socket, server_side=True, do_handshake_on_connect=False)
        threading.Thread(target=self.httpd.serve_forever, daemon=True, name="handy").start()
        log.info("Handy-Mikrofon bereit auf Port %s", self.port)

    def stop(self):
        if self.httpd:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:
                log.debug("Handy-Server nicht sauber beendet", exc_info=True)
            self.httpd = None
