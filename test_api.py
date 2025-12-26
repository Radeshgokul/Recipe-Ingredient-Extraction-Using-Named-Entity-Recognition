"""
Simple test script for the Recipe NER API
"""
import requests
import json

def test_api():
    url = "http://localhost:5000/extract"
    
    # Test cases
    test_recipes = [
        "Add 2 cups of sugar and 1 liter of milk",
        "Mix 500 grams of flour with 3 eggs",
        "Stir in 1/2 cup of chopped parsley",
        "Add 1.5 cups of sugar with 2.5 tablespoons of baking powder"
    ]
    
    print("=" * 60)
    print("Testing Recipe NER API")
    print("=" * 60)
    
    for i, recipe in enumerate(test_recipes, 1):
        print(f"\nTest {i}: {recipe}")
        print("-" * 60)
        
        try:
            response = requests.post(url, json={"recipe": recipe}, timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                print(json.dumps(result, indent=2))
            else:
                print(f"Error {response.status_code}: {response.text}")
        
        except requests.exceptions.ConnectionError:
            print("ERROR: Could not connect to API. Make sure the server is running!")
            print("Start the server with: python app.py")
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_api()

