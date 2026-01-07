"""
Indian University Syllabus Extractor
Reads syllabi from Excel file and extracts structured data
"""

import pandas as pd
import json
import re
from datetime import datetime
import os

class IndianSyllabusExtractor:
    def __init__(self):
        self.extracted_syllabi = []
        
    def read_from_excel(self, excel_file_path):
        """
        Read syllabi from Excel file
        Expected columns: University, Subject, Course_Code, Units, Topics, URL (optional)
        """
        try:
            print(f"📖 Reading syllabi from Excel: {excel_file_path}")
            
            # Read Excel file
            df = pd.read_excel(excel_file_path)
            print(f"   Found {len(df)} rows in Excel")
            
            # Extract syllabi
            syllabi = []
            for idx, row in df.iterrows():
                syllabus = self._parse_excel_row(row)
                if syllabus:
                    syllabi.append(syllabus)
            
            self.extracted_syllabi = syllabi
            print(f"✅ Extracted {len(syllabi)} syllabi from Excel")
            return syllabi
            
        except Exception as e:
            print(f"❌ Error reading Excel: {e}")
            return []
    
    def _parse_excel_row(self, row):
        """Parse a single row from Excel into syllabus structure"""
        try:
            # Extract basic info
            university = str(row.get('University', row.get('Institution', 'UNKNOWN')))
            subject = str(row.get('Subject', row.get('Course_Name', '')))
            course_code = str(row.get('Course_Code', ''))
            
            # Parse units (can be in different formats)
            units = self._parse_units(row)
            
            # Create syllabus structure
            syllabus = {
                'subject': subject,
                'institution': university.upper(),
                'course_title': subject,
                'course_code': course_code,
                'credits': str(row.get('Credits', '3')),
                'source_url': str(row.get('URL', f'Excel: {university}')),
                'type': 'indian_university',
                'scraped_at': datetime.now().isoformat(),
                'units': units,
                'objectives': self._parse_list_field(row.get('Objectives', '')),
                'outcomes': self._parse_list_field(row.get('Outcomes', '')),
                'textbooks': self._parse_list_field(row.get('Textbooks', '')),
                'raw_text': str(row.to_dict())
            }
            
            return syllabus
            
        except Exception as e:
            print(f"   Error parsing row: {e}")
            return None
    
    def _parse_units(self, row):
        """Parse units from Excel row"""
        units = []
        
        # Check if there are separate unit columns (Unit1, Unit2, etc.)
        unit_cols = [col for col in row.index if 'Unit' in str(col) or 'unit' in str(col)]
        
        if unit_cols:
            for i, col in enumerate(unit_cols, 1):
                unit_content = str(row[col])
                if unit_content and unit_content != 'nan':
                    # Parse topics from unit content
                    topics = [t.strip() for t in unit_content.split(',') if t.strip()]
                    if not topics:
                        topics = [unit_content]
                    
                    units.append({
                        'unit_number': self._number_to_roman(i),
                        'title': f'Unit {i}',
                        'topics': topics
                    })
        
        # Alternative: Check for Topics column with unit markers
        elif 'Topics' in row.index or 'Content' in row.index:
            topics_field = row.get('Topics', row.get('Content', ''))
            units = self._parse_topics_with_units(str(topics_field))
        
        # If no units found, create a default structure
        if not units:
            units = [
                {'unit_number': 'I', 'title': 'Core Concepts', 'topics': ['Main topics from syllabus']}
            ]
        
        return units
    
    def _parse_topics_with_units(self, topics_text):
        """Parse topics text that contains unit markers"""
        units = []
        
        # Split by unit markers (Unit 1, Unit I, etc.)
        unit_pattern = r'Unit\s*[IVX\d]+[:\-\s]*'
        parts = re.split(unit_pattern, topics_text, flags=re.IGNORECASE)
        
        for i, part in enumerate(parts[1:], 1):  # Skip first empty part
            if part.strip():
                topics = [t.strip() for t in part.split(',') if t.strip()]
                units.append({
                    'unit_number': self._number_to_roman(i),
                    'title': f'Unit {i}',
                    'topics': topics[:10]  # Limit to 10 topics per unit
                })
        
        return units
    
    def _parse_list_field(self, field_value):
        """Parse comma-separated or newline-separated list"""
        if not field_value or str(field_value) == 'nan':
            return []
        
        field_str = str(field_value)
        
        # Try comma separation first
        if ',' in field_str:
            return [item.strip() for item in field_str.split(',') if item.strip()]
        
        # Try newline separation
        if '\n' in field_str:
            return [item.strip() for item in field_str.split('\n') if item.strip()]
        
        # Return as single item
        return [field_str.strip()]
    
    def _number_to_roman(self, num):
        """Convert number to Roman numeral"""
        val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
        syms = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']
        roman_num = ''
        i = 0
        while num > 0:
            for _ in range(num // val[i]):
                roman_num += syms[i]
                num -= val[i]
            i += 1
        return roman_num
    
    def create_sample_excel_template(self, filename='indian_syllabi_template.xlsx'):
        """Create a sample Excel template for users to fill"""
        sample_data = {
            'University': ['IIT DELHI', 'ANNA UNIVERSITY', 'IIT BOMBAY', 'BITS PILANI'],
            'Subject': ['Object Oriented Programming', 'Object Oriented Programming', 'Data Structures', 'Machine Learning'],
            'Course_Code': ['CSL201', 'CS8392', 'CS202', 'CS301'],
            'Credits': [3, 3, 4, 3],
            'Unit1': [
                'Classes and Objects, Inheritance, Polymorphism, Encapsulation',
                'Classes and Objects, Constructors, Methods, Access Modifiers',
                'Arrays, Linked Lists, Stacks, Queues',
                'Supervised Learning, Regression, Classification'
            ],
            'Unit2': [
                'Abstract Classes, Interfaces, Exception Handling, Packages',
                'Inheritance, Polymorphism, Abstract Classes, Interfaces',
                'Trees, Binary Search Trees, AVL Trees',
                'Unsupervised Learning, Clustering, K-Means'
            ],
            'Unit3': [
                'Collections Framework, Generics, File I/O, Multithreading',
                'Exception Handling, File I/O, Collections Framework',
                'Graphs, Graph Traversal, Shortest Path',
                'Neural Networks, Deep Learning, CNN'
            ],
            'Objectives': [
                'Understand OOP concepts, Apply design patterns',
                'Master Java programming, Design object-oriented systems',
                'Master data structures, Analyze algorithms',
                'Learn ML algorithms, Build ML models'
            ],
            'Outcomes': [
                'Design object-oriented systems',
                'Develop Java applications using OOP principles',
                'Implement efficient data structures',
                'Develop machine learning applications'
            ],
            'Textbooks': [
                'Java: The Complete Reference by Herbert Schildt',
                'Object Oriented Programming with C++ by E Balagurusamy',
                'Introduction to Algorithms by CLRS',
                'Pattern Recognition and Machine Learning by Bishop'
            ],
            'URL': [
                'https://iitd.ac.in/courses/csl201',
                'https://annauniv.edu/courses/cs8392',
                'https://iitb.ac.in/courses/cs202',
                'https://bits-pilani.ac.in/courses/cs301'
            ]
        }
        
        df = pd.DataFrame(sample_data)
        output_path = os.path.join(os.path.dirname(__file__), filename)
        df.to_excel(output_path, index=False, engine='openpyxl')
        print(f"✅ Created sample template: {output_path}")
        return output_path
    
    def save_extracted_to_excel(self, filename='extracted_indian_syllabi.xlsx'):
        """Save extracted syllabi to Excel"""
        if not self.extracted_syllabi:
            print("No syllabi to save")
            return None
        
        # Prepare data for Excel
        excel_data = []
        for syllabus in self.extracted_syllabi:
            row = {
                'University': syllabus.get('institution', ''),
                'Subject': syllabus.get('subject', ''),
                'Course Title': syllabus.get('course_title', ''),
                'Course Code': syllabus.get('course_code', ''),
                'Credits': syllabus.get('credits', ''),
                'Source': syllabus.get('source_url', ''),
                'Type': syllabus.get('type', ''),
                'Units Count': len(syllabus.get('units', [])),
                'Objectives Count': len(syllabus.get('objectives', [])),
                'Extracted At': syllabus.get('scraped_at', '')
            }
            
            # Add unit details
            for i, unit in enumerate(syllabus.get('units', [])[:5], 1):
                row[f'Unit {i}'] = unit.get('title', '')
                row[f'Unit {i} Topics'] = ', '.join(unit.get('topics', [])[:5])
            
            excel_data.append(row)
        
        df = pd.DataFrame(excel_data)
        output_path = os.path.join(os.path.dirname(__file__), filename)
        df.to_excel(output_path, index=False, engine='openpyxl')
        print(f"✅ Saved extracted syllabi to: {output_path}")
        return output_path


# Test function
if __name__ == "__main__":
    extractor = IndianSyllabusExtractor()
    
    # Create sample template
    print("Creating sample Excel template...")
    template_file = extractor.create_sample_excel_template()
    
    # Read from template
    print("\nReading from template...")
    syllabi = extractor.read_from_excel(template_file)
    
    # Show results
    print(f"\n📊 Extracted {len(syllabi)} syllabi:")
    for s in syllabi:
        print(f"  - {s['institution']}: {s['course_title']} ({len(s['units'])} units)")
    
    # Save extracted data
    extractor.save_extracted_to_excel()
