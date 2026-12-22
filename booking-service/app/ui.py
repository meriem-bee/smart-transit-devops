"""Interface web simple du passager, servie par le booking-service sur "/".
Même origine que l'API : aucun CORS, aucun changement de Docker, Jenkins ou Kubernetes.
Le sujet (section 3.2) autorise "a simple web interface" pour démontrer l'application."""
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Transit - Réservation</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 640px; margin: 32px auto; padding: 0 16px; color: #1f2933; }
  h1 { font-size: 22px; margin-bottom: 4px; }
  a.nav { display: inline-block; margin: 4px 0 8px; padding: 6px 12px; border-radius: 6px; background: #e8f0fe; color: #1f6feb; font-weight: 600; text-decoration: none; font-size: 14px; }
  h2 { font-size: 17px; margin-top: 32px; }
  p.sub { color: #52606d; margin-top: 0; }
  label { display: block; margin-top: 12px; font-size: 14px; font-weight: 600; }
  input { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; border: 1px solid #cbd2d9; border-radius: 6px; }
  button { margin-top: 16px; padding: 10px 16px; border: 0; border-radius: 6px; background: #1f6feb; color: #fff; font-weight: 600; cursor: pointer; }
  button.small, a.small { display: inline-block; margin-top: 8px; margin-right: 8px; padding: 6px 12px; border-radius: 6px; background: #52606d; color: #fff; font-size: 13px; font-weight: 600; text-decoration: none; }
  #result { margin-top: 24px; padding: 16px; border: 1px solid #cbd2d9; border-radius: 8px; display: none; }
  #result img { display: block; margin: 12px auto; width: 220px; height: 220px; }
  code { word-break: break-all; font-size: 12px; }
  .error { color: #c62828; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }
  th, td { text-align: left; padding: 6px; border-bottom: 1px solid #e4e7eb; }
  .VALID { color: #1b5e20; font-weight: 600; } .USED { color: #b71c1c; font-weight: 600; } .CANCELLED { color: #8a6d00; font-weight: 600; }
</style>
</head>
<body>
  <h1>Smart Transit</h1>
  <p class="sub">Réserver un trajet et recevoir son ticket QR (paiement simulé).</p>
  <a class="nav" id="nav" href="#">Aller au portique →</a>
  <form id="booking">
    <label>Nom du passager <input name="passenger_name" required minlength="2" value="Amine Benali"></label>
    <label>Email <input name="passenger_email" type="email" required value="amine@example.com"></label>
    <label>Départ <input name="origin" required minlength="2" value="Alger Centre"></label>
    <label>Arrivée <input name="destination" required minlength="2" value="Bab Ezzouar"></label>
    <label>Date du trajet <input name="travel_date" type="date" required></label>
    <button type="submit">Réserver</button>
  </form>
  <div id="result">
    <strong>Ticket créé</strong> <span id="summary"></span>
    <img id="qr" alt="QR du ticket">
    <p>Contenu du QR (à scanner au portique) :</p>
    <code id="payload"></code><br>
    <button class="small" id="copy" type="button">Copier le code du QR</button>
    <a class="small" id="download" download>Télécharger le QR (image)</a>
  </div>
  <p id="error" class="error"></p>

  <h2>Réservations enregistrées</h2>
  <table>
    <thead><tr><th>Passager</th><th>Trajet</th><th>Date</th><th>Statut</th></tr></thead>
    <tbody id="list"></tbody>
  </table>
<script>
  const other = {"8001": "8002", "30081": "30082"}[location.port];
  const nav = document.getElementById("nav");
  if (other) { nav.href = location.protocol + "//" + location.hostname + ":" + other + "/"; } else { nav.style.display = "none"; }

  const form = document.getElementById("booking");
  form.travel_date.value = new Date(Date.now() + 864e5).toISOString().slice(0, 10);

  function cell(row, text, cls) {
    const td = document.createElement("td");
    td.textContent = text;
    if (cls) td.className = cls;
    row.appendChild(td);
  }

  async function loadList() {
    const res = await fetch("/bookings?limit=10");
    const tickets = await res.json();
    const body = document.getElementById("list");
    body.replaceChildren();
    for (const t of tickets) {
      const row = document.createElement("tr");
      cell(row, t.passenger_name);
      cell(row, t.origin + " → " + t.destination);
      cell(row, t.travel_date);
      cell(row, t.status, t.status);
      body.appendChild(row);
    }
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    document.getElementById("error").textContent = "";
    const res = await fetch("/bookings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    const data = await res.json();
    if (!res.ok) {
      document.getElementById("result").style.display = "none";
      document.getElementById("error").textContent = "Réservation refusée : " + JSON.stringify(data.detail);
      return;
    }
    const t = data.ticket;
    document.getElementById("summary").textContent =
      "pour " + t.passenger_name + " : " + t.origin + " → " + t.destination + " le " + t.travel_date + " (" + t.price + " DA)";
    document.getElementById("qr").src = "/bookings/" + t.id + "/qr";
    document.getElementById("download").href = "/bookings/" + t.id + "/qr";
    document.getElementById("download").setAttribute("download", "ticket-" + t.id + ".png");
    document.getElementById("payload").textContent = data.qr_payload;
    document.getElementById("result").style.display = "block";
    loadList();
  });

  document.getElementById("copy").addEventListener("click", async () => {
    const text = document.getElementById("payload").textContent;
    try { await navigator.clipboard.writeText(text); document.getElementById("copy").textContent = "Copié ✔"; }
    catch (e) { window.getSelection().selectAllChildren(document.getElementById("payload")); }
  });

  loadList();
  setInterval(loadList, 5000);
</script>
</body>
</html>"""


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    return PAGE
