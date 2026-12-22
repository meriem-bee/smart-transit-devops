"""Interface web simple du portique, servie par le validation-service sur "/".
Même origine que l'API : aucun CORS, aucun changement de Docker, Jenkins ou Kubernetes.
Le sujet (section 3.2) autorise "a simple web interface" pour démontrer l'application."""
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, Response

router = APIRouter()

PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Transit - Portique</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 640px; margin: 32px auto; padding: 0 16px; color: #1f2933; }
  h1 { font-size: 22px; margin-bottom: 4px; }
  a.nav { display: inline-block; margin: 4px 0 8px; padding: 6px 12px; border-radius: 6px; background: #e8f0fe; color: #1f6feb; font-weight: 600; text-decoration: none; font-size: 14px; }
  h2 { font-size: 17px; margin-top: 32px; }
  p.sub { color: #52606d; margin-top: 0; }
  label { display: block; margin-top: 12px; font-size: 14px; font-weight: 600; }
  input, textarea { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; border: 1px solid #cbd2d9; border-radius: 6px; }
  button { margin-top: 16px; padding: 10px 16px; border: 0; border-radius: 6px; background: #1f6feb; color: #fff; font-weight: 600; cursor: pointer; }
  #result { margin-top: 24px; padding: 20px; border-radius: 8px; font-size: 18px; font-weight: 600; display: none; text-align: center; }
  .ok { background: #e3f5e1; color: #1b5e20; }
  .ko { background: #fde7e7; color: #b71c1c; }
  #stats { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
  .stat { flex: 1; min-width: 110px; padding: 10px; border: 1px solid #e4e7eb; border-radius: 8px; text-align: center; }
  .stat b { display: block; font-size: 20px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }
  th, td { text-align: left; padding: 6px; border-bottom: 1px solid #e4e7eb; }
  .ACCEPTED { color: #1b5e20; font-weight: 600; } td.r { color: #b71c1c; font-weight: 600; }
  .or { margin: 20px 0 4px; color: #52606d; font-size: 14px; }
  #photo-status { font-size: 13px; color: #52606d; margin-top: 6px; }
</style>
</head>
<body>
  <h1>Portique de validation</h1>
  <p class="sub">Deux options : coller le code du QR, ou importer la photo du QR.</p>
  <a class="nav" id="nav" href="#">← Retour à la réservation</a>
  <form id="scan">
    <label>Portique <input name="gate_id" value="GATE-01" required></label>
    <label>Option 1 : code du QR (TKT:...) <textarea name="qr_payload" rows="3" required></textarea></label>
    <button type="submit">Scanner le code</button>
  </form>
  <p class="or">Option 2 : photo ou image du QR</p>
  <input type="file" id="photo" accept="image/*">
  <button type="button" id="scan-photo">Scanner la photo</button>
  <p id="photo-status"></p>
  <div id="result"></div>

  <h2>Statistiques</h2>
  <div id="stats"></div>

  <h2>Derniers scans</h2>
  <table>
    <thead><tr><th>Heure</th><th>Portique</th><th>Résultat</th><th>Message</th></tr></thead>
    <tbody id="history"></tbody>
  </table>
<script src="/ui/jsQR.js"></script>
<script>
  const other = {"8002": "8001", "30082": "30081"}[location.port];
  const nav = document.getElementById("nav");
  if (other) { nav.href = location.protocol + "//" + location.hostname + ":" + other + "/"; } else { nav.style.display = "none"; }

  const form = document.getElementById("scan");
  const result = document.getElementById("result");

  function cell(row, text, cls) {
    const td = document.createElement("td");
    td.textContent = text;
    if (cls) td.className = cls;
    row.appendChild(td);
  }

  async function refresh() {
    const stats = await (await fetch("/stats")).json();
    const box = document.getElementById("stats");
    box.replaceChildren();
    const items = [["Total", stats.total]].concat(Object.entries(stats.by_result));
    for (const [name, count] of items) {
      const div = document.createElement("div");
      div.className = "stat";
      const b = document.createElement("b");
      b.textContent = count;
      div.appendChild(b);
      div.appendChild(document.createTextNode(name));
      box.appendChild(div);
    }
    const scans = await (await fetch("/validations?limit=10")).json();
    const body = document.getElementById("history");
    body.replaceChildren();
    for (const v of scans) {
      const row = document.createElement("tr");
      cell(row, new Date(v.validated_at).toLocaleTimeString());
      cell(row, v.gate_id);
      cell(row, v.result, v.result === "ACCEPTED" ? "ACCEPTED" : "r");
      cell(row, v.message);
      body.appendChild(row);
    }
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(form));
    body.qr_payload = body.qr_payload.trim();
    const res = await fetch("/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    result.style.display = "block";
    result.className = data.valid ? "ok" : "ko";
    const who = data.passenger_name ? " - " + data.passenger_name : "";
    result.textContent = (data.valid ? "✔ " : "✘ ") + (data.result || "ERREUR") + " : " + (data.message || "") + who;
    refresh();
  });

  function readQr(file) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => {
        const scale = Math.min(1, 1000 / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(img.width * scale);
        canvas.height = Math.round(img.height * scale);
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const code = jsQR(pixels.data, pixels.width, pixels.height);
        URL.revokeObjectURL(img.src);
        code ? resolve(code.data) : reject(new Error("aucun QR trouvé dans l'image"));
      };
      img.onerror = () => reject(new Error("image illisible"));
      img.src = URL.createObjectURL(file);
    });
  }

  document.getElementById("scan-photo").addEventListener("click", async () => {
    const status = document.getElementById("photo-status");
    const file = document.getElementById("photo").files[0];
    if (!file) { status.textContent = "Choisir d'abord une image du QR."; return; }
    try {
      form.qr_payload.value = await readQr(file);
      status.textContent = "QR lu dans l'image ✔";
      form.requestSubmit();
    } catch (e) {
      status.textContent = "Lecture impossible : " + e.message;
    }
  });

  refresh();
  setInterval(refresh, 5000);
</script>
</body>
</html>"""


JSQR = Path(__file__).parent / "static" / "jsQR.js"  # jsQR 1.4.0 (Apache-2.0), lit un QR dans une image


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    return PAGE


@router.get("/ui/jsQR.js", include_in_schema=False)
def jsqr() -> Response:
    return Response(JSQR.read_bytes(), media_type="application/javascript")