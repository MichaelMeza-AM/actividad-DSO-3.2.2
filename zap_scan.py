import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError

ZAP = "http://zap:8080"
TARGET = "http://jenkins:5000/hello?name=TEST"

def api(path, **params):
    url = ZAP + path + "?" + urlencode(params)
    try:
        with urlopen(url, timeout=60) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError('ZAP respondió: ' + exc.read().decode(errors='replace')) from exc

api("/JSON/core/action/accessUrl/", url=TARGET, followRedirects="true")
scan_id = api("/JSON/ascan/action/scan/", url=TARGET, recurse="false")["scan"]
print(f"ZAP: análisis iniciado, ID {scan_id}", flush=True)

for attempt in range(90):
    progress = int(api("/JSON/ascan/view/status/", scanId=scan_id)["status"])
    if attempt % 6 == 0:
        print(f"ZAP: {progress}%", flush=True)
    if progress == 100:
        break
    time.sleep(5)
else:
    raise RuntimeError("ZAP no terminó el análisis dentro del tiempo previsto")

report = Path("reports/zap-report.html")
report.parent.mkdir(exist_ok=True)
with urlopen(ZAP + "/OTHER/core/other/htmlreport/", timeout=60) as response:
    report.write_bytes(response.read())
print(f"Reporte ZAP generado: {report}", flush=True)
