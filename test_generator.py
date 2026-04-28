import os
import json
from main import FlashcardGenerator

def test_with_sample_countries():
    """Test the generator with a small sample of countries"""
    
    # Create a small sample for testing
    sample_countries = {
        "US": {
            "name": "United States",
            "capital": "Washington, D.C.",
            "continent": "NA",
            "continent_name": "North America",
            "currency": "$ - USD - United States Dollar"
        },
        "FR": {
            "name": "France",
            "capital": "Paris",
            "continent": "EU",
            "continent_name": "Europe",
            "currency": "€ - EUR - Euro"
        },
        "JP": {
            "name": "Japan",
            "capital": "Tokyo",
            "continent": "AS",
            "continent_name": "Asia",
            "currency": "¥ - JPY - Japanese Yen"
        }
    }
    
    # Save sample data
    with open('sample_countries.json', 'w', encoding='utf-8') as f:
        json.dump(sample_countries, f, indent=2, ensure_ascii=False)
    
    # Test the generator
    print("Testing flashcard generator with sample countries...")
    
    generator = FlashcardGenerator()
    
    # Override the get_countries_data method to use sample
    original_method = generator.get_countries_data
    def get_sample_data():
        with open('sample_countries.json', 'r', encoding='utf-8') as f:
            countries_json = json.load(f)
        
        countries_data = []
        for code, country_info in countries_json.items():
            countries_data.append({
                'code': code,
                'name': country_info['name'],
                'capital': country_info['capital'],
                'continent': country_info['continent'],
                'continent_name': country_info['continent_name'],
                'currency': country_info.get('currency', 'Currency info not available')
            })
        return countries_data
    
    generator.get_countries_data = get_sample_data
    
    # Generate PDF
    try:
        output_file = generator.create_flashcard_pdf("test_flashcards.pdf")
        print(f"Test successful! Output file: {output_file}")
        
        # Clean up
        if os.path.exists('sample_countries.json'):
            os.remove('sample_countries.json')
            
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == '__main__':
    test_with_sample_countries()