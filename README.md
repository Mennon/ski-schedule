# Skidkalendern 2026/27

Statisk sida (ingen build). Tävlingarna ligger i `data.js` – redigera där.

## Publicera på GitHub Pages
1. Skapa ett repo och pusha innehållet i den här mappen till `master`.
2. Repo → Settings → Pages → Source: **Deploy from a branch**, branch `master`, mapp `/ (root)`.
3. GitHub publicerar sidan vid varje push till `master`.

## Lokalt
Öppna `index.html` i webbläsaren.

## Data
- `EVENTS` i `data.js` är tävlingarna (världscupsetapper och mästerskap), `RACES` är loppen per tävling:
  `"<sport>|<startdatum>": [[datum, starttid, text], …]`. Starttid är svensk tid, tom om okänd.
- En tävling utan `RACES` visas som en rad med tävlingsperioden. Hitta inte på lopp som saknas.
- Datum kommer från Wikipedia och FasterSkier/ProXC. Poster med `confirmed: false` har motstridiga
  källor och visas med ⚠. Kontrollera mot IBU/FIS.
- **Skidskytte** uppdateras automatiskt: `tools/update_biathlon.py` hämtar loppen från IBU
  (biathlonresults.com, via paketet `biathlonresults`) och skriver om alla `"biathlon|…"`-poster i
  `RACES`. `EVENTS` ändras inte; en IBU-tävling som inte ryms i någon `EVENTS`-post hoppas över med en
  varning. Workflowen `update-biathlon.yml` kör skriptet varje dag och öppnar en PR om något ändrats.
  Lokalt: `pip install -r tools/requirements.txt` och `python tools/update_biathlon.py` (`--check`
  ändrar inget). IBU kräver en nyckel som paketet läser från sajten, så det kan sluta fungera om IBU
  ändrar något.
- **Längdskidor**: starttider från Aftonbladets tv-tidsartiklar, som inte går att hämta automatiskt.
  Läs sidan i webbläsaren (t.ex. via Claude in Chrome) när tiderna ska uppdateras.
- `index.html` gör om `EVENTS` + `RACES` till en platt lista (adaptern överst i skriptet). Ändra inte
  datat för att få sidan att se annorlunda ut.

## Designprinciper (så vyn förblir konsekvent)
- **Tittarordning:** en enda lista, sorterad på datum och tid, över båda sporterna. Skidskytte och
  längdskidor är lika viktiga; världscupen eller mästerskapet är en liten etikett på raden, inte en rubrik.
  Lopp utan tid visar "–" och hamnar sist den dagen.
- **Standardvy:** idag och allt kommande, plus de två senaste tävlingsdagarna (dagar med lopp) som
  slutade för högst två dagar sedan. Filtren tillämpas före detta urval. "Visa alla avslutade" visar hela säsongen.
- **Avslutat:** ett lopp är avslutat två timmar efter starttiden i Europe/Stockholm (sluttider saknas).
  Lopp utan tid är avslutade först när dagen är slut. Dagrubriken blir grå först när alla dagens lopp är
  avslutade, och "Kommande" skiljer avslutat från kommande.
- **Sporten ska synas även på avslutade lopp:** randig stapel och tonad sporttagg i sportens egen färg
  (`--bia`, `--xc`). Bara titel, tid, "✓ Avslutad"-taggen och dagrubriken blir grå.
- **Fälla ihop:** avslutade dagar kan fällas ihop per dag eller alla på en gång. En halvfärdig dag får en
  rad som döljer bara de avslutade loppen.
- **Text och tema:** svenska, versal bara i början av meningen, typografiska citattecken (’). Ljust och
  mörkt läge följer `prefers-color-scheme` via CSS-variabler. Tangentbordsfokus ska vara synligt.
