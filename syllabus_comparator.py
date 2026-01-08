import math
from collections import Counter
from io import BytesIO
import json
import re
from openpyxl import Workbook

class SyllabusComparator:
    def __init__(self):
        self._stopwords = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has', 'have',
            'in', 'is', 'it', 'its', 'of', 'on', 'or', 'that', 'the', 'to', 'was', 'were',
            'will', 'with'
        }
        
    def extract_text_from_syllabus(self, syllabus):
        """Extract all text content from syllabus for comparison"""
        text_parts = []
        
        # Course information
        if isinstance(syllabus, dict):
            text_parts.append(syllabus.get('course_title', ''))
            text_parts.append(syllabus.get('subject', ''))
            
            # Objectives
            if 'course_objectives' in syllabus:
                objectives = syllabus['course_objectives']
                if isinstance(objectives, list):
                    text_parts.extend(objectives)
            
            # Units
            if 'units' in syllabus:
                for unit in syllabus['units']:
                    if isinstance(unit, dict):
                        text_parts.append(unit.get('title', ''))
                        topics = unit.get('topics', [])
                        if isinstance(topics, list):
                            text_parts.extend(topics)
            
            # Outcomes
            if 'course_outcomes' in syllabus:
                outcomes = syllabus['course_outcomes']
                if isinstance(outcomes, list):
                    text_parts.extend(outcomes)
            
            # Textbooks
            if 'textbooks' in syllabus:
                textbooks = syllabus['textbooks']
                if isinstance(textbooks, list):
                    text_parts.extend(textbooks)
        
        return ' '.join(str(part) for part in text_parts if part)
    
    def calculate_similarity_score(self, text1, text2):
        """Calculate cosine similarity between two texts"""
        try:
            if not text1 or not text2:
                return 0.0

            vec1 = self._text_to_vector(text1)
            vec2 = self._text_to_vector(text2)
            if not vec1 or not vec2:
                return 0.0

            # Cosine similarity between sparse vectors
            common = set(vec1.keys()) & set(vec2.keys())
            dot = sum(vec1[t] * vec2[t] for t in common)
            norm1 = math.sqrt(sum(v * v for v in vec1.values()))
            norm2 = math.sqrt(sum(v * v for v in vec2.values()))
            if norm1 == 0.0 or norm2 == 0.0:
                return 0.0
            return float(dot / (norm1 * norm2))
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0

    def _tokenize(self, text):
        tokens = re.findall(r"[a-z0-9]+", str(text).lower())
        return [t for t in tokens if t and t not in self._stopwords]

    def _text_to_vector(self, text):
        tokens = self._tokenize(text)
        return Counter(tokens)
    
    def compare_units(self, generated_unit, existing_units):
        """Compare a generated unit with existing units"""
        if not existing_units:
            return {'similarity_score': 0.0, 'best_match': None}
        
        # Extract text from generated unit
        gen_text = self._extract_unit_text(generated_unit)
        
        best_score = 0.0
        best_match = None
        
        for existing_unit in existing_units:
            exist_text = self._extract_unit_text(existing_unit)
            score = self.calculate_similarity_score(gen_text, exist_text)
            
            if score > best_score:
                best_score = score
                best_match = existing_unit
        
        return {
            'similarity_score': round(best_score * 100, 2),
            'best_match': best_match
        }
    
    def _extract_unit_text(self, unit):
        """Extract text from a unit"""
        if not isinstance(unit, dict):
            return str(unit)
        
        text_parts = [
            unit.get('title', ''),
            ' '.join(unit.get('topics', [])),
            ' '.join(unit.get('practicals', []))
        ]
        
        return ' '.join(str(part) for part in text_parts if part)
    
    def compare_syllabi(self, generated_syllabus, existing_syllabi):
        """
        Compare generated syllabus with multiple existing syllabi
        Returns detailed comparison scores
        """
        if not existing_syllabi:
            return {
                'overall_score': 0.0,
                'unit_wise_scores': [],
                'comparisons': []
            }
        
        # Extract text from generated syllabus
        gen_text = self.extract_text_from_syllabus(generated_syllabus)
        
        comparisons = []
        all_scores = []
        
        # Compare with each existing syllabus
        for idx, existing in enumerate(existing_syllabi):
            exist_text = self.extract_text_from_syllabus(existing)
            
            # Calculate overall similarity
            overall_similarity = self.calculate_similarity_score(gen_text, exist_text)
            all_scores.append(overall_similarity)
            
            comparison = {
                'index': idx,
                'institution': existing.get('institution', f'Source {idx+1}'),
                'source_url': existing.get('source_url', ''),
                'overall_similarity': round(overall_similarity * 100, 2),
                'unit_comparisons': []
            }
            
            # Unit-wise comparison
            if 'units' in generated_syllabus and 'units' in existing:
                gen_units = generated_syllabus['units']
                exist_units = existing['units']
                
                for gen_unit in gen_units:
                    unit_comparison = self.compare_units(gen_unit, exist_units)
                    comparison['unit_comparisons'].append({
                        'unit_number': gen_unit.get('unit_number', ''),
                        'unit_title': gen_unit.get('title', ''),
                        'similarity_score': unit_comparison['similarity_score']
                    })
            
            comparisons.append(comparison)
        
        # Calculate average scores
        avg_overall_score = (sum(all_scores) / len(all_scores)) * 100 if all_scores else 0.0
        
        # Unit-wise average scores
        unit_wise_scores = []
        if 'units' in generated_syllabus:
            for gen_unit in generated_syllabus['units']:
                unit_scores = []
                for comp in comparisons:
                    for unit_comp in comp['unit_comparisons']:
                        if unit_comp['unit_number'] == gen_unit.get('unit_number', ''):
                            unit_scores.append(unit_comp['similarity_score'])
                
                avg_unit_score = (sum(unit_scores) / len(unit_scores)) if unit_scores else 0.0
                unit_wise_scores.append({
                    'unit_number': gen_unit.get('unit_number', ''),
                    'unit_title': gen_unit.get('title', ''),
                    'average_similarity': round(avg_unit_score, 2)
                })
        
        return {
            'overall_score': round(avg_overall_score, 2),
            'unit_wise_scores': unit_wise_scores,
            'comparisons': comparisons,
            'total_sources_compared': len(existing_syllabi)
        }
    
    def generate_comparison_report(self, comparison_results):
        """Generate a detailed comparison report"""
        report = {
            'summary': {
                'overall_similarity': comparison_results['overall_score'],
                'total_sources': comparison_results['total_sources_compared'],
                'quality_rating': self._get_quality_rating(comparison_results['overall_score'])
            },
            'unit_wise_analysis': comparison_results['unit_wise_scores'],
            'source_wise_analysis': []
        }
        
        # Add source-wise details
        for comp in comparison_results['comparisons']:
            source_detail = {
                'institution': comp['institution'],
                'url': comp['source_url'],
                'similarity': comp['overall_similarity'],
                'units': comp['unit_comparisons']
            }
            report['source_wise_analysis'].append(source_detail)
        
        return report
    
    def _get_quality_rating(self, score):
        """Get quality rating based on similarity score"""
        if score >= 80:
            return "Excellent - Highly aligned with existing syllabi"
        elif score >= 60:
            return "Good - Well aligned with existing syllabi"
        elif score >= 40:
            return "Fair - Moderately aligned with existing syllabi"
        elif score >= 20:
            return "Poor - Limited alignment with existing syllabi"
        else:
            return "Very Poor - Minimal alignment with existing syllabi"
    
    def save_comparison_to_excel(self, comparison_results, generated_syllabus, filename='syllabus_comparison.xlsx'):
        """Save comparison results to Excel with multiple sheets"""
        wb = Workbook()

        # Sheet 1: Summary
        ws_summary = wb.active
        ws_summary.title = 'Summary'
        ws_summary.append(['Metric', 'Value'])
        ws_summary.append(['Overall Similarity Score', f"{comparison_results.get('overall_score', 0)}%"])
        ws_summary.append(['Total Sources Compared', comparison_results.get('total_sources_compared', 0)])
        ws_summary.append(['Quality Rating', self._get_quality_rating(comparison_results.get('overall_score', 0))])

        # Sheet 2: Unit-wise Comparison
        ws_units = wb.create_sheet('Unit-wise Scores')
        ws_units.append(['Unit Number', 'Unit Title', 'Average Similarity (%)', 'Rating'])
        for unit in comparison_results.get('unit_wise_scores', []):
            ws_units.append([
                unit.get('unit_number', ''),
                unit.get('unit_title', ''),
                unit.get('average_similarity', 0),
                self._get_quality_rating(unit.get('average_similarity', 0))
            ])

        # Sheet 3: Source-wise Comparison
        ws_sources = wb.create_sheet('Source-wise Scores')
        ws_sources.append(['Institution', 'Source URL', 'Overall Similarity (%)', 'Rating'])
        for comp in comparison_results.get('comparisons', []):
            ws_sources.append([
                comp.get('institution', ''),
                comp.get('source_url', ''),
                comp.get('overall_similarity', 0),
                self._get_quality_rating(comp.get('overall_similarity', 0))
            ])

        # Sheet 4: Detailed Unit Comparisons
        ws_detailed = wb.create_sheet('Detailed Comparison')
        ws_detailed.append(['Institution', 'Unit Number', 'Unit Title', 'Similarity (%)', 'Rating'])
        for comp in comparison_results.get('comparisons', []):
            for unit_comp in comp.get('unit_comparisons', []):
                ws_detailed.append([
                    comp.get('institution', ''),
                    unit_comp.get('unit_number', ''),
                    unit_comp.get('unit_title', ''),
                    unit_comp.get('similarity_score', 0),
                    self._get_quality_rating(unit_comp.get('similarity_score', 0))
                ])

        bio = BytesIO()
        wb.save(bio)
        bio.seek(0)
        print(f"Comparison report generated in-memory: {filename}")
        return bio.getvalue()


# Test function
if __name__ == "__main__":
    comparator = SyllabusComparator()
    
    # Sample data
    generated = {
        'course_title': 'Machine Learning',
        'units': [
            {'unit_number': 'I', 'title': 'Introduction', 'topics': ['ML Basics', 'Algorithms']}
        ]
    }
    
    existing = [
        {
            'institution': 'MIT',
            'units': [
                {'unit_number': '1', 'title': 'Intro to ML', 'topics': ['ML Fundamentals', 'Basic Algorithms']}
            ]
        }
    ]
    
    results = comparator.compare_syllabi(generated, existing)
    print(f"Comparison Score: {results['overall_score']}%")
