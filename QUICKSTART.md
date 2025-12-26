# Quick Start Guide - Recipe NER Project

## Step-by-Step Instructions to Run the Project

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)
- Internet connection (to download dependencies)

---

## Method 1: Running Locally (Recommended for First Time)

### Step 1: Install Dependencies

Open a terminal/command prompt in the `recipe-ner` directory and run:

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Collecting Flask==3.0.0
Collecting flask-cors==4.0.0
...
Successfully installed Flask-3.0.0 flask-cors-4.0.0 spacy-3.7.2 ...
```

### Step 2: Download spaCy English Model

```bash
python -m spacy download en_core_web_sm
```

**Expected Output:**
```
✔ Download and installation successful
You can now load the package via spacy.load("en_core_web_sm")
```

### Step 3: Train the NER Model

This is the most important step - it creates the trained model that the API will use:

```bash
python ner/train.py
```

**Expected Output:**
```
Loading training data...
Loaded 50 training examples
Loading base English model...
Training model with 50 examples for 100 iterations...
Iteration 0, Loss: 2.3456
Iteration 10, Loss: 1.2345
...
Iteration 90, Loss: 0.1234

Model saved to ner\model

Testing model on sample text...
Text: Add 2 cups of sugar and 1 liter of milk
Entities found:
  QUANTITY: 2
  UNIT: cups
  INGREDIENT: sugar
  QUANTITY: 1
  UNIT: liter
  INGREDIENT: milk

Training complete!
```

**Note:** This step takes 5-10 minutes. The model will be saved in `ner/model/` directory.

### Step 4: Start the Flask API Server

```bash
python app.py
```

**Expected Output:**
```
Starting Recipe NER API...
Loading model from ner\model...
Model loaded successfully!
 * Running on http://0.0.0.0:5000
 * Press CTRL+C to quit
```

**Keep this terminal window open** - the API is now running!

### Step 5: Test the API (See the Output)

Open a **NEW terminal window** and run one of these commands:

#### Option A: Using cURL (Windows PowerShell)

```powershell
curl -X POST http://localhost:5000/extract -H "Content-Type: application/json" -d '{\"recipe\": \"Add 2 cups of sugar and 1 liter of milk\"}'
```

#### Option B: Using cURL (Git Bash / Linux / Mac)

```bash
curl -X POST http://localhost:5000/extract \
  -H "Content-Type: application/json" \
  -d '{"recipe": "Add 2 cups of sugar and 1 liter of milk"}'
```

#### Option C: Using Python (Easiest!)

Create a file `test_api.py`:

```python
import requests
import json

url = "http://localhost:5000/extract"
data = {
    "recipe": "Add 2 cups of sugar and 1 liter of milk"
}

response = requests.post(url, json=data)
print(json.dumps(response.json(), indent=2))
```

Then run:
```bash
pip install requests
python test_api.py
```

#### Option D: Using Browser (Health Check Only)

Open your browser and go to:
```
http://localhost:5000/health
```

You should see:
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

### Step 6: View the Output

**Expected API Response:**
```json
{
  "ingredients": [
    {
      "name": "sugar",
      "quantity": "2",
      "unit": "cups"
    },
    {
      "name": "milk",
      "quantity": "1",
      "unit": "liter"
    }
  ]
}
```

---

## Method 2: Using Docker (After Training)

### Step 1: Train the Model First (Same as Method 1, Steps 1-3)

You still need to train the model locally first, or the Docker container won't have a model to use.

### Step 2: Build Docker Image

```bash
docker build -t recipe-ner .
```

**Expected Output:**
```
Sending build context to Docker daemon...
Step 1/10 : FROM python:3.11-slim
...
Successfully built abc123def456
Successfully tagged recipe-ner:latest
```

### Step 3: Run Docker Container

```bash
docker run -p 5000:5000 recipe-ner
```

**Expected Output:**
```
Starting Recipe NER API...
Loading model from /app/ner/model...
Model loaded successfully!
 * Running on http://0.0.0.0:5000
```

### Step 4: Test the API

Use the same testing methods as Step 5 in Method 1.

---

## Where to See the Output

### 1. **API Response Output**
   - **Location**: Terminal/Command Prompt where you ran the curl/Python command
   - **Format**: JSON with extracted ingredients

### 2. **API Server Logs**
   - **Location**: Terminal where `python app.py` is running
   - **Shows**: Model loading status, incoming requests, errors

### 3. **Training Output**
   - **Location**: Terminal where `python ner/train.py` ran
   - **Shows**: Training progress, loss values, test results

### 4. **Model Files**
   - **Location**: `ner/model/` directory
   - **Contains**: Trained model files (created after training)

---

## Troubleshooting

### Problem: "Model not found"
**Solution**: Make sure you ran `python ner/train.py` first and it completed successfully.

### Problem: "en_core_web_sm not found"
**Solution**: Run `python -m spacy download en_core_web_sm`

### Problem: "Port 5000 already in use"
**Solution**: 
- Stop the other application using port 5000, OR
- Change the port in `app.py`: `app.run(host='0.0.0.0', port=5001)`

### Problem: Import errors
**Solution**: Make sure you're in the `recipe-ner` directory when running commands.

---

## Example Test Cases

Try these recipes to see different outputs:

1. **Simple recipe:**
   ```json
   {"recipe": "Add 2 cups of sugar"}
   ```

2. **Multiple ingredients:**
   ```json
   {"recipe": "Mix 500 grams of flour with 3 eggs and add 1 teaspoon of salt"}
   ```

3. **Fractional quantities:**
   ```json
   {"recipe": "Stir in 1/2 cup of chopped parsley"}
   ```

4. **Decimal quantities:**
   ```json
   {"recipe": "Add 1.5 cups of sugar with 2.5 tablespoons of baking powder"}
   ```

---

## Quick Verification

Run the setup verification script to check everything:

```bash
python setup.py
```

This will tell you what's installed and what's missing.

---

## Summary

1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Download spaCy model: `python -m spacy download en_core_web_sm`
3. ✅ Train model: `python ner/train.py` (takes 5-10 minutes)
4. ✅ Start API: `python app.py` (keep running)
5. ✅ Test API: Use curl/Python/browser in another terminal
6. ✅ See output: JSON response in terminal or browser

**The API runs on `http://localhost:5000`**

