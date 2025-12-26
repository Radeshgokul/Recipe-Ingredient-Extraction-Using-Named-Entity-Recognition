# Recipe Ingredient Extraction Using Named Entity Recognition

A production-ready Flask REST API that extracts ingredients, quantities, and units from cooking recipe text using a custom-trained spaCy Named Entity Recognition (NER) model.

## 🎯 Project Overview

This project demonstrates how to build a complete NLP microservice that:
- Trains a custom NER model on recipe data
- Extracts structured information (ingredients, quantities, units) from unstructured text
- Provides a RESTful API for ingredient extraction
- Runs in a Docker container for easy deployment

## 🛠️ Tech Stack

- **Python 3.11**: Core programming language
- **Flask 3.0**: Web framework for REST API
- **spaCy 3.7**: NLP library for NER model training and inference
- **Docker**: Containerization for deployment
- **spaCy English Model (en_core_web_sm)**: Base model for transfer learning

## 📁 Project Structure

```
recipe-ner/
├── app.py                 # Flask REST API application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker container configuration
├── README.md             # This file
├── data/
│   ├── raw_recipes.txt   # Raw recipe sentences (30-50 examples)
│   ├── annotations.json  # spaCy-formatted training annotations
│   └── sample_requests.json  # Sample API requests and expected outputs
├── ner/
│   ├── train.py          # NER model training script
│   ├── config.cfg        # spaCy training configuration (optional)
│   └── model/            # Trained model directory (created after training)
└── utils/
    └── postprocess.py    # Entity post-processing and normalization
```

## 🧠 NER Approach

### Why Named Entity Recognition?

NER is ideal for this task because:
1. **Structured Extraction**: Recipes contain specific patterns - quantities (numbers), units (cups, grams), and ingredients (food items)
2. **Pattern Learning**: spaCy's NER can learn these patterns from annotated examples
3. **Generalization**: The trained model can extract entities from new recipes not seen during training
4. **Efficiency**: NER is fast and can process text in real-time

### Entity Labels

The model recognizes three entity types:
- **INGREDIENT**: Food items (e.g., "sugar", "flour", "chicken breast")
- **QUANTITY**: Numeric values (e.g., "2", "1.5", "1/2")
- **UNIT**: Measurement units (e.g., "cups", "grams", "tablespoons")

### Training Process

1. **Base Model**: Starts with `en_core_web_sm` for pre-trained word embeddings
2. **Custom Labels**: Adds INGREDIENT, QUANTITY, and UNIT labels
3. **Transfer Learning**: Fine-tunes the NER component on recipe data
4. **Loss Function**: Uses cross-entropy loss to minimize prediction errors
5. **Iterations**: Trains for 100 iterations to learn patterns

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Docker (optional, for containerized deployment)
- 2GB+ RAM (for model training and inference)

### Installation

1. **Clone or download the project**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Download spaCy English model**:
```bash
python -m spacy download en_core_web_sm
```

4. **Train the NER model**:
```bash
python ner/train.py
```

This will:
- Load training data from `data/annotations.json`
- Train the model for 100 iterations
- Save the trained model to `ner/model/`

**Note**: Training takes 5-10 minutes depending on your system.

### Running the API

#### Option 1: Direct Python Execution

```bash
python app.py
```

The API will start on `http://localhost:5000`

#### Option 2: Docker (Recommended)

1. **Build the Docker image**:
```bash
docker build -t recipe-ner .
```

2. **Run the container**:
```bash
docker run -p 5000:5000 recipe-ner
```

**Note**: Make sure you've trained the model first (the model files need to be in `ner/model/` before building the Docker image).

## 📡 API Usage

### Endpoints

#### `POST /extract`

Extract ingredients from recipe text.

**Request**:
```json
{
  "recipe": "Add 2 cups of sugar and 1 liter of milk"
}
```

**Response**:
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

#### `GET /health`

Health check endpoint to verify the API is running.

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

### Example cURL Commands

```bash
# Extract ingredients
curl -X POST http://localhost:5000/extract \
  -H "Content-Type: application/json" \
  -d '{"recipe": "Mix 500 grams of flour with 3 eggs"}'

# Health check
curl http://localhost:5000/health
```

### Example Python Client

```python
import requests

url = "http://localhost:5000/extract"
data = {
    "recipe": "Add 2 cups of sugar and 1 liter of milk"
}

response = requests.post(url, json=data)
print(response.json())
```

## 🧪 Testing

Sample requests and expected outputs are provided in `data/sample_requests.json`.

Test the API with various recipe formats:
- Simple recipes: "Add 2 cups of sugar"
- Complex recipes: "Mix 500 grams of flour with 3 eggs and add 1 teaspoon of salt"
- Fractional quantities: "Stir in 1/2 cup of chopped parsley"
- Decimal quantities: "Add 1.5 cups of sugar"

## 📊 Dataset

The training dataset consists of:
- **50 recipe sentences** in `data/raw_recipes.txt`
- **spaCy-formatted annotations** in `data/annotations.json`
- **Entity types**: INGREDIENT, QUANTITY, UNIT

### Annotation Format

Annotations follow spaCy's training format:
```json
{
  "text": "Add 2 cups of sugar",
  "entities": [
    [4, 5, "QUANTITY"],
    [6, 10, "UNIT"],
    [14, 19, "INGREDIENT"]
  ]
}
```

Where `[start, end, label]` represents character offsets and entity label.

## 🔧 Post-Processing

The `utils/postprocess.py` module:
- **Combines entities**: Matches quantities and units with their ingredients
- **Normalizes output**: Converts fractions to decimals, handles missing values
- **Handles edge cases**: Manages recipes with missing quantities or units

## 🐳 Docker Setup

The Dockerfile:
- Uses Python 3.11 slim base image
- Installs system and Python dependencies
- Downloads spaCy English model
- Copies application code and trained model
- Exposes port 5000
- Includes health check

### Building and Running

```bash
# Build image
docker build -t recipe-ner .

# Run container
docker run -p 5000:5000 recipe-ner

# Run in detached mode
docker run -d -p 5000:5000 --name recipe-ner-api recipe-ner
```

## 🎨 Why No UI?

This project is designed as a **backend AI microservice**, not a full-stack application. Here's why:

1. **Separation of Concerns**: The API focuses solely on NLP processing
2. **Reusability**: Multiple frontends (web, mobile, CLI) can use the same API
3. **Scalability**: Backend services can be scaled independently
4. **Integration**: Easy to integrate into existing systems or workflows
5. **Industry Standard**: Most production NLP systems are API-first

A frontend can be added separately if needed, but the core value is in the NLP processing capability.

## 📝 Error Handling

The API handles:
- **Empty input**: Returns 400 with error message
- **Invalid JSON**: Returns 400 with error message
- **Model loading failure**: Returns 500 with error message
- **Processing errors**: Returns 500 with error details

## 🔍 Model Performance

The model is trained on 50 examples for 100 iterations. For production use:
- **More training data**: Add more annotated recipes (100-500 examples)
- **More iterations**: Increase training iterations (200-500)
- **Hyperparameter tuning**: Adjust learning rate, dropout, batch size
- **Evaluation**: Add validation set and metrics (precision, recall, F1)

## 🚧 Future Improvements

- [ ] Add validation dataset and evaluation metrics
- [ ] Support for more entity types (cooking methods, temperatures)
- [ ] Batch processing endpoint for multiple recipes
- [ ] Model versioning and A/B testing
- [ ] Logging and monitoring (e.g., Prometheus, Grafana)
- [ ] Rate limiting and authentication
- [ ] Unit tests and integration tests

## 📄 License

This project is provided as-is for educational and demonstration purposes.

## 👥 Contributing

This is a demonstration project. For production use, consider:
- Adding comprehensive tests
- Implementing proper logging
- Adding API documentation (OpenAPI/Swagger)
- Setting up CI/CD pipelines
- Adding monitoring and alerting

## 🙏 Acknowledgments

- spaCy team for the excellent NLP library
- Flask team for the lightweight web framework
- Docker for containerization technology

---

**Built with ❤️ for NLP and Backend Engineering**

