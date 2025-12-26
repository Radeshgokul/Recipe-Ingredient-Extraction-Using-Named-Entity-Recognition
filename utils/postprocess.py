"""
Post-processing utilities for NER entity extraction.

This module combines extracted INGREDIENT, QUANTITY, and UNIT entities
into structured ingredient objects. It handles cases where quantities
or units might be missing and normalizes the output format.
"""

from typing import List, Dict, Optional, Tuple


def find_closest_entity(target_entity, other_entities, entity_type):
    """
    Find the closest entity of a specific type to the target entity.
    
    This is used to match quantities and units with their corresponding ingredients.
    For example, "2 cups" should be matched with "sugar" in "Add 2 cups of sugar".
    
    Args:
        target_entity: The entity to find matches for (usually an INGREDIENT)
        other_entities: List of all other entities
        entity_type: Type of entity to find (QUANTITY or UNIT)
        
    Returns:
        The closest matching entity or None
    """
    target_start = target_entity.start_char
    target_end = target_entity.end_char
    
    candidates = [e for e in other_entities if e.label_ == entity_type]
    
    if not candidates:
        return None
    
    # Find the entity with the smallest distance to the target
    # Prefer entities that come before the ingredient (typical recipe format)
    closest = None
    min_distance = float('inf')
    
    for candidate in candidates:
        # Calculate distance (prefer entities before the ingredient)
        if candidate.end_char <= target_start:
            distance = target_start - candidate.end_char
        elif candidate.start_char >= target_end:
            distance = candidate.start_char - target_end
        else:
            # Overlapping or adjacent - very close
            distance = 0
        
        if distance < min_distance:
            min_distance = distance
            closest = candidate
    
    # Only return if reasonably close (within 50 characters)
    if min_distance <= 50:
        return closest
    
    return None


def normalize_quantity(quantity_text: str) -> str:
    """
    Normalize quantity text to a standard format.
    
    Handles fractions (1/2 -> 0.5), decimals, and whole numbers.
    
    Args:
        quantity_text: Raw quantity text from NER
        
    Returns:
        Normalized quantity string
    """
    if not quantity_text:
        return ""
    
    # Handle fractions
    if '/' in quantity_text:
        try:
            parts = quantity_text.split('/')
            if len(parts) == 2:
                numerator = float(parts[0].strip())
                denominator = float(parts[1].strip())
                result = numerator / denominator
                return str(result)
        except (ValueError, ZeroDivisionError):
            pass
    
    # Return as-is if it's already a number
    return quantity_text.strip()


def normalize_unit(unit_text: str) -> str:
    """
    Normalize unit text to lowercase.
    
    Args:
        unit_text: Raw unit text from NER
        
    Returns:
        Normalized unit string (lowercase)
    """
    if not unit_text:
        return ""
    return unit_text.lower().strip()


def normalize_ingredient(ingredient_text: str) -> str:
    """
    Normalize ingredient text.
    
    Removes common prefixes like "chopped", "sliced", "ground" etc.
    and converts to lowercase for consistency.
    
    Args:
        ingredient_text: Raw ingredient text from NER
        
    Returns:
        Normalized ingredient name
    """
    if not ingredient_text:
        return ""
    
    # Common prefixes to remove
    prefixes = ["chopped", "sliced", "diced", "ground", "minced", "grated"]
    
    text = ingredient_text.lower().strip()
    
    for prefix in prefixes:
        if text.startswith(prefix + " "):
            text = text[len(prefix) + 1:]
    
    return text.strip()


def combine_entities(entities: List) -> List[Dict]:
    """
    Combine INGREDIENT, QUANTITY, and UNIT entities into structured objects.
    
    This function groups related entities together. For example:
    - Input: QUANTITY="2", UNIT="cups", INGREDIENT="sugar"
    - Output: {"name": "sugar", "quantity": "2", "unit": "cups"}
    
    Args:
        entities: List of spaCy entity objects
        
    Returns:
        List of dictionaries with ingredient information
    """
    # Separate entities by type
    ingredients = [e for e in entities if e.label_ == "INGREDIENT"]
    quantities = [e for e in entities if e.label_ == "QUANTITY"]
    units = [e for e in entities if e.label_ == "UNIT"]
    
    result = []
    
    # Process each ingredient
    for ingredient in ingredients:
        ingredient_obj = {
            "name": normalize_ingredient(ingredient.text),
            "quantity": "",
            "unit": ""
        }
        
        # Find the closest quantity and unit for this ingredient
        quantity = find_closest_entity(ingredient, quantities, "QUANTITY")
        unit = find_closest_entity(ingredient, units, "UNIT")
        
        if quantity:
            ingredient_obj["quantity"] = normalize_quantity(quantity.text)
        
        if unit:
            ingredient_obj["unit"] = normalize_unit(unit.text)
        
        # Only add if we have at least an ingredient name
        if ingredient_obj["name"]:
            result.append(ingredient_obj)
    
    # Handle cases where we have quantities/units but no ingredients
    # (shouldn't happen often, but good to handle edge cases)
    for quantity in quantities:
        # Check if this quantity was already matched
        matched = any(
            q.text == quantity.text and 
            abs(q.start_char - quantity.start_char) < 5
            for item in result
            for q in quantities
            if q.text == quantity.text
        )
        
        if not matched:
            # Create a partial entry
            unit = find_closest_entity(quantity, units, "UNIT")
            result.append({
                "name": "",
                "quantity": normalize_quantity(quantity.text),
                "unit": normalize_unit(unit.text) if unit else ""
            })
    
    return result


def postprocess_entities(entities: List) -> Dict:
    """
    Main post-processing function.
    
    Takes raw NER entities and returns structured JSON format.
    
    Args:
        entities: List of spaCy entity objects
        
    Returns:
        Dictionary with "ingredients" key containing list of ingredient objects
    """
    ingredients = combine_entities(entities)
    
    return {
        "ingredients": ingredients
    }


