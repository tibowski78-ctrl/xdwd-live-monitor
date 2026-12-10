# XDWD Live Monitor

Pagina web mobile-first per monitorare **Xtrackers MSCI World UCITS ETF 1C** (ISIN `IE00BJ0KDQ92`).

## Fonte dei dati
Il backend usa il pacchetto open-source `justetf-scraping` per leggere il flusso WebSocket delle quotazioni Gettex in EUR esposto da JustETF. Mantiene una connessione e pubblica l'ultima quotazione ricevuta.

**Nota importante:** non è un'API ufficiale di JustETF. Il flusso e il pacchetto possono cambiare senza preavviso. Gli aggiornamenti arrivano quando Gettex pubblica nuove quotazioni; fuori dagli orari di negoziazione il valore può restare fermo.

## Avvio locale
```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
Aprire http://localhost:8000.

## Deploy
Configurato per Render: comando di build `pip install -r requirements.txt`; comando di avvio `uvicorn main:app --host 0.0.0.0 --port $PORT`. Non servono chiavi API né database.
