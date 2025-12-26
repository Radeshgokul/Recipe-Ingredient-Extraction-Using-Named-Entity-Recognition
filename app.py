"""
Flask REST API for Recipe Ingredient Extraction

This API provides an endpoint to extract ingredients, quantities, and units
from recipe text using a trained spaCy NER model.

Endpoints:
    POST /extract - Extract ingredients from recipe text

Example Request:
    {
        "recipe": "Add 2 cups of sugar and 1 liter of milk"
    }

Example Response:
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
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import spacy
from pathlib import Path
import sys
from utils.postprocess import postprocess_entities

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# Global variable to store the loaded model
nlp_model = None


def load_model():
    """
    Load the trained spaCy NER model.
    
    This function is called once when the API starts.
    The model is loaded into memory and reused for all requests.
    
    Returns:
        Loaded spaCy model or None if loading fails
    """
    global nlp_model
    
    try:
        # Path to the trained model
        model_path = Path(__file__).parent / "ner" / "model"
        
        if not model_path.exists():
            raise FileNotFoundError(
                f"Model not found at {model_path}. "
                "Please train the model first using ner/train.py"
            )
        
        print(f"Loading model from {model_path}...")
        nlp_model = spacy.load(str(model_path))
        print("Model loaded successfully!")
        
        return nlp_model
    
    except Exception as e:
        print(f"Error loading model: {str(e)}", file=sys.stderr)
        return None


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify the API is running.
    
    Returns:
        JSON response with status
    """
    return jsonify({
        "status": "healthy",
        "model_loaded": nlp_model is not None
    }), 200


@app.route('/extract', methods=['POST'])
def extract_ingredients():
    """
    Extract ingredients, quantities, and units from recipe text.
    
    Request Body:
        {
            "recipe": "string"  # Recipe text to process
        }
    
    Returns:
        JSON response with extracted ingredients
        
    Error Responses:
        400: Bad Request (missing or invalid input)
        500: Internal Server Error (model not loaded or processing error)
    """
    # Check if model is loaded
    if nlp_model is None:
        return jsonify({
            "error": "Model not loaded. Please check server logs."
        }), 500
    
    # Validate request
    if not request.is_json:
        return jsonify({
            "error": "Request must be JSON"
        }), 400
    
    data = request.get_json()
    
    # Check if recipe field exists
    if 'recipe' not in data:
        return jsonify({
            "error": "Missing 'recipe' field in request body"
        }), 400
    
    recipe_text = data['recipe']
    
    # Validate recipe text
    if not recipe_text or not isinstance(recipe_text, str):
        return jsonify({
            "error": "Recipe text must be a non-empty string"
        }), 400
    
    if not recipe_text.strip():
        return jsonify({
            "error": "Recipe text cannot be empty"
        }), 400
    
    try:
        # Process the recipe text with the NER model
        doc = nlp_model(recipe_text)
        
        # Extract entities
        entities = list(doc.ents)
        
        # Post-process entities into structured format
        result = postprocess_entities(entities)
        
        return jsonify(result), 200
    
    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Error processing recipe: {str(e)}", file=sys.stderr)
        return jsonify({
            "error": f"Error processing recipe: {str(e)}"
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "error": "Endpoint not found. Use POST /extract to extract ingredients."
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({
        "error": "Method not allowed"
    }), 405


if __name__ == '__main__':
    # Load the model when the application starts
    print("Starting Recipe NER API...")
    model = load_model()
    
    if model is None:
        print("WARNING: Model failed to load. API will not function correctly.", file=sys.stderr)
        print("Please train the model first using: python ner/train.py", file=sys.stderr)
    
    # Run the Flask app
    # In production, use a proper WSGI server like gunicorn
    app.run(host='0.0.0.0', port=5000, debug=False)

