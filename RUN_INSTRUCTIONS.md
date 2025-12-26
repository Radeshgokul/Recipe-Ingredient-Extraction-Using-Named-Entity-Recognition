How to Run the Project

Step 1: Start the Server

Open a terminal and run:

```powershell
cd recipe-ner
python app.py
```

**Keep this terminal open!** You should see:
```
Model loaded successfully!
Running on http://0.0.0.0:5000
```

---

## Step 2: Test the API

Open a **new terminal** and run:

```powershell
cd recipe-ner
python test_api.py
```

**Output:** You'll see JSON with extracted ingredients like:
```json
{
  "ingredients": [
    {
      "name": "sugar",
      "quantity": "2",
      "unit": "cups"
    }
  ]
}
```

---

## Quick Test (Alternative)

Instead of `test_api.py`, you can test with:

```powershell
python -c "import requests; import json; r = requests.post('http://localhost:5000/extract', json={'recipe': 'Add 2 cups of sugar'}); print(json.dumps(r.json(), indent=2))"
```

---

## Where to See Output

- **Terminal 2** (where you run test): Shows JSON with extracted ingredients
- **Terminal 1** (where server runs): Shows server logs

---

## Stop the Server

Press `CTRL + C` in Terminal 1

---

## Troubleshooting

- **Can't connect?** Make sure Terminal 1 is running `python app.py`
- **Model not found?** Run `python ner/train.py` first
- **Port in use?** Change port 5000 to 5001 in `app.py`

---

**API URL:** http://localhost:5000/extract
