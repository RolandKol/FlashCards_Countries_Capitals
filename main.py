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
            if is_capital:
                # Use different style for capital flags (w80 for smaller, different style)
                flag_url = f"https://flagcdn.com/w80/{country_code.lower()}.png"
            else:
                # Regular country flags
                flag_url = f"https://flagcdn.com/w320/{country_code.lower()}.png"
            
            headers = {
                'User-Agent': 'FlashCardsApp/1.0 (https://github.com/yourusername/flashcards)'
            }
            response = requests.get(flag_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Save flag image
            directory = self.capital_flags_dir if is_capital else self.flags_dir
            filename = f"{directory}/{country_code}.png"
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            # If it's a capital flag, create a modified version
            if is_capital:
                self.create_capital_flag_style(filename)
            
            return filename
        except Exception as e:
            print(f"Error downloading flag for {country_code}: {e}")
            return None
    
    def create_capital_flag_style(self, flag_path, is_capital=False):
        """Create a different style for flags with thin borders"""
        try:
            with Image.open(flag_path) as img:
                # Handle palette images with transparency properly
                if img.mode == 'P':
                    # Check if image has transparency
                    if 'transparency' in img.info:
                        # Convert to RGBA to preserve transparency
                        img = img.convert('RGBA')
                    else:
                        # Convert to RGB
                        img = img.convert('RGB')
                elif img.mode == 'RGBA':
                    # Keep RGBA as is
                    pass
                else:
                    # Convert other modes to RGB
                    img = img.convert('RGB')
                
                if is_capital:
                    # Create a distinct style for capital flags
                    from PIL import ImageDraw, ImageFilter, ImageOps
                    
                    # Make image smaller for capital flags
                    width, height = img.size
                    new_size = (int(width * 0.75), int(height * 0.75))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                    
                    # Create a rounded rectangle mask for capital flags
                    mask = Image.new('L', new_size, 0)
                    draw = ImageDraw.Draw(mask)
                    corner_radius = min(new_size) // 8
                    draw.rounded_rectangle([(0, 0), new_size], radius=corner_radius, fill=255)
                    
                    # Apply rounded corners
                    if img.mode != 'RGBA':
                        img = img.convert('RGBA')
                    img.putalpha(mask)
                    
                    # Add elegant double border for capital flags
                    img = ImageOps.expand(img, border=2, fill='navy')  # Navy outer border
                    img = ImageOps.expand(img, border=1, fill='gold')   # Gold inner border
                    
                    final_img = img
                else:
                    # Country flags - simple thin border
                    from PIL import ImageOps
                    final_img = ImageOps.expand(img, border=1, fill='black')
                
                # Save the modified flag
                final_img.save(flag_path)
        except Exception as e:
            print(f"Error modifying flag: {e}")
    
    def get_capital_flag_url(self, country_code):
        """Get capital city flag URL if available"""
        try:
            with open('capital_flags_data.json', 'r') as f:
                capital_flags = json.load(f)
            return capital_flags.get('capital_flags', {}).get(country_code)
        except:
            return None
    
    def has_official_capital_flag(self, country_code):
        """Check if country has an official capital flag (not in no_official_capital_flag list)"""
        try:
            with open('capital_flags_data.json', 'r') as f:
                capital_flags = json.load(f)
            no_official_list = capital_flags.get('no_official_capital_flag', [])
            return country_code not in no_official_list
        except:
            # If we can't read the file, assume no official flag
            return False
    
    def download_capital_flag(self, country_code):
        """Create a stylized capital flag from country flag"""
        # Don't try to download capital city flags - they're unreliable
        # Instead, create a distinct styled version of the country flag
        
        try:
            # Download country flag at smaller size for capital
            flag_url = f"https://flagcdn.com/w160/{country_code.lower()}.png"
            headers = {
                'User-Agent': 'FlashCardsApp/1.0 (https://github.com/yourusername/flashcards)'
            }
            response = requests.get(flag_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            filename = f"{self.capital_flags_dir}/{country_code}.png"
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            # Create distinct capital flag style
            self.create_capital_flag_style(filename, is_capital=True)
            return filename
        except Exception as e:
            # Quietly fail if country flag download fails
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
                    'continent_name': country_info['continent_name'],
                    'currency': country_info.get('currency', 'Currency info not available')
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
            # Download country flag with thin border
            flag_file = self.download_flag(country['code'])
            if flag_file:
                self.create_capital_flag_style(flag_file, is_capital=False)
            
            # Try to download capital city specific flag
            capital_flag_file = self.download_capital_flag(country['code'])
            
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
            back_card_content.append(Paragraph(f"Capital: {country['capital']}", title_style))
            back_card_content.append(Paragraph(country['continent_name'], subtitle_style))
            back_card_content.append(Spacer(1, 6))
            
            # No capital city flags - they should be different from country flags or not shown at all
            # Instead, add a decorative element to distinguish capital from country
            from reportlab.platypus import Table, TableStyle
            from reportlab.lib import colors
            
            # Create a simple decorative element for capital
            capital_indicator = Table([['⭐', 'CAPITAL CITY']], colWidths=[30, 100])
            capital_indicator.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.darkblue),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
            ]))
            back_card_content.append(capital_indicator)
            
            back_card_content.append(Spacer(1, 4))
            
            # Add currency information (format: symbol - code - name)
            currency_info = country.get('currency', 'Currency info not available')
            
            if currency_info:
                currency_style = ParagraphStyle(
                    'CurrencyStyle',
                    parent=styles['Normal'],
                    fontSize=9,
                    alignment=1,  # Center alignment
                    spaceAfter=3
                )
                back_card_content.append(Paragraph(currency_info, currency_style))
            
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
