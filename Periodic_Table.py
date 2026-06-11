import os
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import black, HexColor
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

# elements_data.json is file must be created based on PeriodicTableJSON.json
# from https://github.com/Bowserinator/Periodic-Table-JSON
# thanks Bowserinator and the team for Periodic-Table-JSON!!! it helped a lot!


class ElementFlashcardGenerator:
    def __init__(self):
        self.card_width = 85 * mm
        self.card_height = 60 * mm
        self.margin = 10 * mm

        # Nice printable category colors for the back side
        self.category_colors = {
            "diatomic nonmetal": HexColor("#A8DADC"),
            "polyatomic nonmetal": HexColor("#A8DADC"),
            "noble gas": HexColor("#B2E0FF"),
            "alkali metal": HexColor("#FFCCBC"),
            "alkaline earth metal": HexColor("#FFEBB8"),
            "transition metal": HexColor("#B2DFDB"),
            "post-transition metal": HexColor("#E0BBE4"),
            "metalloid": HexColor("#C5E1A5"),
            "lanthanide": HexColor("#F8C1CC"),
            "actinide": HexColor("#F4B6B6"),
            "default": HexColor("#E8E8E8")
        }

    def get_elements_data(self):
        try:
            with open('elements_data.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("elements", [])
        except Exception as e:
            print(f"Error loading elements_data.json: {e}")
            print(
                "Download it from: https://raw.githubusercontent.com/Bowserinator/Periodic-Table-JSON/master/PeriodicTableJSON.json")
            return []

    def get_category_color(self, category):
        return self.category_colors.get(category.lower(), self.category_colors["default"])

    def create_flashcard_pdf(self, output_filename="element_flashcards.pdf"):
        elements = self.get_elements_data()
        if not elements:
            return None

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

        # Styles
        name_style = ParagraphStyle(
            'Name',
            parent=styles['Heading1'],
            fontSize=20,
            alignment=TA_CENTER,
            spaceAfter=8,
            leading=22
        )

        number_style = ParagraphStyle(
            'Number',
            parent=styles['Normal'],
            fontSize=28,
            alignment=TA_CENTER,
            spaceAfter=0,
            leading=30
        )

        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER,
            spaceAfter=4
        )

        detail_style = ParagraphStyle(
            'Detail',
            parent=styles['Normal'],
            fontSize=9,
            alignment=TA_CENTER,
            spaceAfter=3
        )

        for i, elem in enumerate(elements):
            name = elem.get("name", "")
            symbol = elem.get("symbol", "")
            number = elem.get("number", "")
            mass = elem.get("atomic_mass", "")
            category = elem.get("category", "unknown")
            period = elem.get("period", "")
            group = elem.get("group", "")
            block = elem.get("block", "")
            econfig = elem.get("electron_configuration", "")

            bg_color = self.get_category_color(category)

            # === FRONT CARD (Clean - only Name + Atomic Number) ===
            front_content = [
                Paragraph(name, name_style),
                Paragraph(f"#{number}", number_style),
            ]

            # === BACK CARD (Rich details + category color) ===
            back_content = [
                Paragraph(f"<b>{symbol}</b> — {name}", name_style),
                Paragraph(f"Atomic Number: <b>{number}</b>", subtitle_style),
                Paragraph(f"Atomic Mass: <b>{mass}</b> u", subtitle_style),
                Spacer(1, 8),
                Paragraph(f"Category: {category.title()}", detail_style),
                Paragraph(f"Period {period} • Group {group} • {block.upper()} block", detail_style),
                Paragraph(f"Electron Configuration:", detail_style),
                Paragraph(f"<font size='8'>{econfig}</font>", detail_style),
            ]

            # Create side-by-side cards
            card_table = Table([[front_content, back_content]],
                               colWidths=[self.card_width, self.card_width],
                               rowHeights=[self.card_height])

            card_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 2, black),
                ('LEFTPADDING', (0, 0), (-1, -1), 15),
                ('RIGHTPADDING', (0, 0), (-1, -1), 15),
                ('TOPPADDING', (0, 0), (-1, -1), 15),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
                # Background color only on the back side
                ('BACKGROUND', (1, 0), (1, 0), bg_color),
            ]))

            story.append(card_table)
            story.append(Spacer(1, 8))

            # Page break every 4 cards
            if (i + 1) % 4 == 0:
                story.append(Spacer(1, 25))

        doc.build(story)
        print(f"✅ Flashcard PDF generated: {output_filename}")
        print(f"Total elements: {len(elements)}")
        return output_filename


def main():
    print("Generating Chemical Elements Flashcards...")
    generator = ElementFlashcardGenerator()
    output_file = generator.create_flashcard_pdf()
    print(f"\nDone! → {output_file}")


if __name__ == '__main__':
    main()