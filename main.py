import os
import requests
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import black, white
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from PIL import Image
import json

class FlashcardGenerator:
    def __init__(self):
        self.card_width = 85 * mm  # A4 width (210mm) / 2 - margin
        self.card_height = 60 * mm  # A4 height (297mm) / 4 - margin
        self.margin = 10 * mm
        self.flag_size = (40 * mm, 25 * mm)
        self.flags_dir = "flags"
        self.capital_flags_dir = "capital_flags"
        
        # Create directories for flags
        os.makedirs(self.flags_dir, exist_ok=True)
        os.makedirs(self.capital_flags_dir, exist_ok=True)
    
    def get_continent_name(self, continent_code):
        """Convert continent code to full name"""
        continent_mapping = {
            'AF': 'Africa',
            'AN': 'Antarctica', 
            'AS': 'Asia',
            'EU': 'Europe',
            'NA': 'North America',
            'OC': 'Oceania',
            'SA': 'South America'
        }
        return continent_mapping.get(continent_code, continent_code)
    
    def download_flag(self, country_code, is_capital=False):
        """Download country flag from flagcdn.com"""
        try:
            # Use lowercase country code for flagcdn
            flag_url = f"https://flagcdn.com/w320/{country_code.lower()}.png"
            response = requests.get(flag_url, timeout=10)
            response.raise_for_status()
            
            # Save flag image
            directory = self.capital_flags_dir if is_capital else self.flags_dir
            filename = f"{directory}/{country_code}.png"
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            return filename
        except Exception as e:
            print(f"Error downloading flag for {country_code}: {e}")
            return None
    
    def get_countries_data(self):
        """Extract countries data from JSON file"""
        countries_data = []
        
        try:
            with open('countries_data.json', 'r', encoding='utf-8') as f:
                countries_json = json.load(f)
            
            for code, country_info in countries_json.items():
                countries_data.append({
                    'code': code,
                    'name': country_info['name'],
                    'capital': country_info['capital'],
                    'continent': country_info['continent'],
                    'continent_name': country_info['continent_name']
                })
        
        except FileNotFoundError:
            print("Error: countries_data.json file not found!")
            return []
        except json.JSONDecodeError:
            print("Error: Invalid JSON in countries_data.json file!")
            return []
        
        return countries_data
    
    def create_flashcard_pdf(self, output_filename="country_capital_flashcards.pdf"):
        """Generate PDF flashcards"""
        # Get countries data
        countries_data = self.get_countries_data()
        
        # Create PDF
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=A4,
            leftMargin=self.margin,
            rightMargin=self.margin,
            topMargin=self.margin,
            bottomMargin=self.margin
        )
        
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=1,  # Center alignment
            spaceAfter=6
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle', 
            parent=styles['Normal'],
            fontSize=12,
            alignment=1,  # Center alignment
            spaceAfter=3
        )
        
        # Process countries in pairs (front and back)
        for i, country in enumerate(countries_data):
            # Download flags if not exists
            flag_file = self.download_flag(country['code'])
            capital_flag_file = self.download_flag(country['code'], is_capital=True)
            
            # Create table for this country (2 cards side by side)
            card_data = []
            
            # Create individual cards using KeepTogether
            from reportlab.platypus import KeepTogether
            
            # Front card content
            front_card_content = []
            front_card_content.append(Paragraph(country['name'], title_style))
            front_card_content.append(Paragraph(f"Code: {country['code']}", subtitle_style))
            front_card_content.append(Spacer(1, 6))
            
            # Add flag if available
            if flag_file and os.path.exists(flag_file):
                try:
                    from reportlab.platypus import Image as RLImage
                    flag_img = RLImage(flag_file, width=self.flag_size[0], height=self.flag_size[1])
                    flag_img.hAlign = 'CENTER'
                    front_card_content.append(flag_img)
                except Exception as e:
                    print(f"Error processing flag for {country['name']}: {e}")
            
            # Back card content
            back_card_content = []
            back_card_content.append(Paragraph(country['capital'], title_style))
            back_card_content.append(Paragraph(country['continent_name'], subtitle_style))
            back_card_content.append(Spacer(1, 6))
            
            # Add flag if available
            if capital_flag_file and os.path.exists(capital_flag_file):
                try:
                    from reportlab.platypus import Image as RLImage
                    flag_img = RLImage(capital_flag_file, width=self.flag_size[0], height=self.flag_size[1])
                    flag_img.hAlign = 'CENTER'
                    back_card_content.append(flag_img)
                except Exception as e:
                    print(f"Error processing capital flag for {country['capital']}: {e}")
            
            # Create table with the two cards
            card_table = Table([[front_card_content, back_card_content]], 
                             colWidths=[self.card_width, self.card_width])
            
            card_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 1, black),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            story.append(card_table)
            story.append(Spacer(1, 10))  # Add space between cards
            
            # Add page break every 4 cards (2 rows)
            if (i + 1) % 4 == 0:
                story.append(Spacer(1, 20))
        
        # Build PDF
        doc.build(story)
        print(f"Flashcard PDF generated: {output_filename}")
        print(f"Total countries processed: {len(countries_data)}")
        
        return output_filename

def main():
    """Main function to generate flashcards"""
    print("Generating Country-Capital Flashcards...")
    print("This may take a few minutes as flags are being downloaded...")
    
    generator = FlashcardGenerator()
    output_file = generator.create_flashcard_pdf()
    
    print(f"\nFlashcards generated successfully!")
    print(f"Output file: {output_file}")
    print(f"Flags saved in: {generator.flags_dir}/ and {generator.capital_flags_dir}/")

if __name__ == '__main__':
    main()
