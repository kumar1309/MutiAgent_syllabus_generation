import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import json
import re

class SyllabusComparator:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        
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
            
            # Create TF-IDF vectors
            tfidf_matrix = self.vectorizer.fit_transform([text1, text2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return float(similarity)
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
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
        avg_overall_score = np.mean(all_scores) * 100 if all_scores else 0.0
        
        # Unit-wise average scores
        unit_wise_scores = []
        if 'units' in generated_syllabus:
            for gen_unit in generated_syllabus['units']:
                unit_scores = []
                for comp in comparisons:
                    for unit_comp in comp['unit_comparisons']:
                        if unit_comp['unit_number'] == gen_unit.get('unit_number', ''):
                            unit_scores.append(unit_comp['similarity_score'])
                
                avg_unit_score = np.mean(unit_scores) if unit_scores else 0.0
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
        import os
        
        # Sheet 1: Summary
        summary_data = {
            'Metric': ['Overall Similarity Score', 'Total Sources Compared', 'Quality Rating'],
            'Value': [
                f"{comparison_results['overall_score']}%",
                comparison_results['total_sources_compared'],
                self._get_quality_rating(comparison_results['overall_score'])
            ]
        }
        df_summary = pd.DataFrame(summary_data)
        
        # Sheet 2: Unit-wise Comparison
        unit_data = []
        for unit in comparison_results['unit_wise_scores']:
            unit_data.append({
                'Unit Number': unit['unit_number'],
                'Unit Title': unit['unit_title'],
                'Average Similarity (%)': unit['average_similarity'],
                'Rating': self._get_quality_rating(unit['average_similarity'])
            })
        df_units = pd.DataFrame(unit_data)
        
        # Sheet 3: Source-wise Comparison
        source_data = []
        for comp in comparison_results['comparisons']:
            source_data.append({
                'Institution': comp['institution'],
                'Source URL': comp['source_url'],
                'Overall Similarity (%)': comp['overall_similarity'],
                'Rating': self._get_quality_rating(comp['overall_similarity'])
            })
        df_sources = pd.DataFrame(source_data)
        
        # Sheet 4: Detailed Unit Comparisons
        detailed_data = []
        for comp in comparison_results['comparisons']:
            for unit_comp in comp['unit_comparisons']:
                detailed_data.append({
                    'Institution': comp['institution'],
                    'Unit Number': unit_comp['unit_number'],
                    'Unit Title': unit_comp['unit_title'],
                    'Similarity (%)': unit_comp['similarity_score'],
                    'Rating': self._get_quality_rating(unit_comp['similarity_score'])
                })
        df_detailed = pd.DataFrame(detailed_data)
        
        # Save to Excel with multiple sheets
        output_path = os.path.join(os.path.dirname(__file__), filename)
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
            df_units.to_excel(writer, sheet_name='Unit-wise Scores', index=False)
            df_sources.to_excel(writer, sheet_name='Source-wise Scores', index=False)
            df_detailed.to_excel(writer, sheet_name='Detailed Comparison', index=False)
        
        print(f"Comparison report saved to: {output_path}")
        return output_path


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
