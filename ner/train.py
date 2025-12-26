"""
spaCy NER Model Training Script

This script trains a custom Named Entity Recognition (NER) model
to extract INGREDIENT, QUANTITY, and UNIT entities from recipe text.

Why NER for this task?
- NER is ideal for extracting structured information (entities) from unstructured text
- Recipes contain specific patterns: quantities (numbers), units (cups, grams), and ingredients
- spaCy's NER can learn these patterns from annotated examples
- The model can generalize to new recipes not seen during training

Training Process:
1. Load base English model (en_core_web_sm) for transfer learning
2. Add custom entity labels (INGREDIENT, QUANTITY, UNIT)
3. Convert training data to spaCy format
4. Train the NER component using backpropagation
5. Save the trained model for use in the API

Loss Calculation:
- spaCy uses a cross-entropy loss function for NER
- The model learns to predict entity boundaries and labels
- Training minimizes the difference between predicted and actual entity spans
"""

import json
import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
import random
from pathlib import Path


def load_training_data(annotations_path):
    """
    Load training data from JSON file and convert to spaCy format.
    
    Args:
        annotations_path: Path to annotations.json file
        
    Returns:
        List of spaCy training examples
    """
    with open(annotations_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    training_data = []
    for item in data:
        text = item['text']
        entities = item['entities']
        
        # Convert to spaCy format: (text, {"entities": [(start, end, label), ...]})
        entities_list = []
        for start, end, label in entities:
            entities_list.append((start, end, label))
        
        training_data.append((text, {"entities": entities_list}))
    
    return training_data


def train_ner_model(training_data, output_dir, n_iter=100):
    """
    Train a custom NER model on recipe data.
    
    Args:
        training_data: List of (text, annotations) tuples
        output_dir: Directory to save the trained model
        n_iter: Number of training iterations
    """
    # Load base English model
    # This provides pre-trained word embeddings and linguistic features
    print("Loading base English model...")
    nlp = spacy.load("en_core_web_sm")
    
    # Get the NER component (or create it if it doesn't exist)
    if "ner" not in nlp.pipe_names:
        ner = nlp.create_pipe("ner")
        nlp.add_pipe("ner", last=True)
    else:
        ner = nlp.get_pipe("ner")
    
    # Add custom entity labels
    # These are the three types of entities we want to extract
    labels = ["INGREDIENT", "QUANTITY", "UNIT"]
    for label in labels:
        ner.add_label(label)
    
    # Disable other pipeline components during training for efficiency
    # We only need to train the NER component
    other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
    with nlp.disable_pipes(*other_pipes):
        # Initialize the model with random weights if it's a new component
        nlp.initialize()
        
        print(f"Training model with {len(training_data)} examples for {n_iter} iterations...")
        
        # Training loop
        # We use multiple iterations to allow the model to learn patterns
        for iteration in range(n_iter):
            # Shuffle training data for each iteration
            random.shuffle(training_data)
            
            # Create spaCy Example objects
            examples = []
            for text, annotations in training_data:
                doc = nlp.make_doc(text)
                example = Example.from_dict(doc, annotations)
                examples.append(example)
            
            # Create minibatches for efficient training
            # Using compounding batch sizes: start small, increase gradually
            batches = minibatch(examples, size=compounding(4.0, 32.0, 1.001))
            
            losses = {}
            for batch in batches:
                # Update the model with this batch
                # The update() method performs backpropagation and updates weights
                nlp.update(batch, losses=losses, drop=0.2)  # drop=0.2 is dropout for regularization
            
            # Print progress every 10 iterations
            if iteration % 10 == 0:
                print(f"Iteration {iteration}, Loss: {losses.get('ner', 0):.4f}")
    
    # Save the trained model
    output_path = Path(output_dir)
    if not output_path.exists():
        output_path.mkdir(parents=True, exist_ok=True)
    
    nlp.to_disk(output_path)
    print(f"\nModel saved to {output_path}")
    
    # Test the model on a sample
    print("\nTesting model on sample text...")
    test_text = "Add 2 cups of sugar and 1 liter of milk"
    doc = nlp(test_text)
    print(f"Text: {test_text}")
    print("Entities found:")
    for ent in doc.ents:
        print(f"  {ent.label_}: {ent.text}")


if __name__ == "__main__":
    # Paths
    annotations_path = Path(__file__).parent.parent / "data" / "annotations.json"
    model_output_dir = Path(__file__).parent / "model"
    
    # Load training data
    print("Loading training data...")
    training_data = load_training_data(annotations_path)
    print(f"Loaded {len(training_data)} training examples")
    
    # Train the model
    # n_iter=100 means 100 passes through the training data
    # More iterations = better learning but longer training time
    train_ner_model(training_data, model_output_dir, n_iter=100)
    
    print("\nTraining complete!")


