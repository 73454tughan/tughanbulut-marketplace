# Tughanbulut Marketplace

Tughanbulut Kurtulush (73454) maintains this Flask store. The team reports a 50/50 contribution.

Partner — [Umid Kalbizada (72995)](https://github.com/vistula-team-project-72995/umid-marketplace)

Our products come from SQLite. Partner products are read-only and loaded by the backend on each page visit. Local products remain accessible during a partner outage.

```mermaid
flowchart LR
  A[Umid] --- C[(Umid SQLite)]
  B[Tughanbulut] --- D[(Tughanbulut SQLite)]
  A -->|GET /api/products| B
  B -->|GET /api/products| A
```

## Run locally in PowerShell

```powershell
python -m pip install -r requirements.txt
$env:PORT="5002"
$env:PARTNER_API_URL="http://127.0.0.1:5001"
python app.py
```

Open http://127.0.0.1:5002/ and run the partner repository separately.

## REST API

```bash
curl http://localhost:5002/api/products
```

```json
{"source":"Tughanbulut Marketplace","products":[]}
```

```bash
curl -X POST http://localhost:5002/api/products -H 'Content-Type: application/json' -d '{"name":"Mouse","description":"USB","price":12,"stock":3}'
```

Example 201 response

```json
{"id":1,"name":"Mouse","description":"USB","price":12,"stock":3,"source":"Tughanbulut Marketplace"}
```

GET /api/products/1 reads the item. PUT on that URL replaces it using the POST body format. DELETE removes it and returns 204.

## Deployment

[Live store](https://tughanbulut-market-73454.tuan-kurtulush1234.workers.dev) · [Partner store](https://umid-market-72995.tuan-kurtulush1234.workers.dev) · [Products API](https://tughanbulut-market-73454.tuan-kurtulush1234.workers.dev/api/products)

Production uses worker.js and a dedicated Cloudflare D1 database. Each Worker sends GET /api/products through its PARTNER service binding. The Flask version above uses local SQLite. The public demo allows anyone to edit or delete products.

Run `npx wrangler deploy` with access to the configured account to update this Worker. schema.sql initializes a fresh database.

## Local integration

![Both inventories](integration.png)
