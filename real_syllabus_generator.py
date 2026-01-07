"""
Real Syllabus Generator using Groq API (Primary) with Gemini fallback
Generates realistic Indian university syllabi for comparison
"""

from groq import Groq
import google.generativeai as genai
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

class RealSyllabusGenerator:
    def __init__(self):
        # Use Groq as primary (better free tier limits)
        self.groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        
        # Keep Gemini as fallback
        try:
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            self.gemini_model = genai.GenerativeModel('gemini-2.0-flash-exp')
        except:
            self.gemini_model = None
    
    def generate_indian_university_syllabi(self, subject, num_universities=4):
        """Generate realistic syllabi from Indian universities using Groq (primary) or Gemini (fallback)"""
        
        prompt = f"""
You are an expert in Indian university syllabi. Generate REALISTIC and DETAILED syllabi for "{subject}" from these 4 Indian universities:

1. IIT Delhi
2. Anna University (Chennai)
3. IIT Bombay
4. BITS Pilani

For EACH university, provide:
- University name
- Course code (realistic format)
- Course title
- Credits
- 5 Units with DETAILED topics (at least 6-8 topics per unit)

IMPORTANT RULES:
1. Make syllabi REALISTIC - based on actual Indian university patterns
2. Each unit should have 6-8 detailed topics
3. Topics should be SPECIFIC academic concepts (e.g., "Binary Search Trees", "Dijkstra's Algorithm")
4. NO tool names (Spring Boot, React, etc.)
5. NO version numbers
6. Focus on THEORY and FUNDAMENTALS
7. Make each university's syllabus slightly different but covering same domain

Return as JSON array with this EXACT structure:
[
  {{
    "university": "IIT DELHI",
    "course_code": "CSL201",
    "course_title": "Object Oriented Programming",
    "credits": 3,
    "units": [
      {{
        "unit_number": "I",
        "title": "Introduction to OOP",
        "topics": [
          "Classes and Objects",
          "Data Abstraction and Encapsulation",
          "Inheritance and Polymorphism",
          "Method Overloading and Overriding",
          "Constructors and Destructors",
          "Access Specifiers and Modifiers",
          "Static Members and Methods",
          "This Pointer and References"
        ]
      }},
      ... 4 more units
    ]
  }},
  ... 3 more universities
]

Generate for subject: {subject}
"""
        
        try:
            print(f"🤖 Using Groq AI to generate realistic syllabi for {subject}...")
            
            # Use Groq for generation (better free tier)
            chat_completion = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.3-70b-versatile",  # Updated active model
                temperature=0.7,
                max_tokens=8000
            )
            response_text = chat_completion.choices[0].message.content
            
            # Clean response
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            # Remove control characters
            cleaned_text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', response_text.strip())
            
            # Parse JSON
            syllabi = json.loads(cleaned_text)
            
            # Convert to standard format
            formatted_syllabi = []
            for syl in syllabi:
                formatted = {
                    'institution': syl.get('university', 'UNKNOWN'),
                    'course_code': syl.get('course_code', 'CS000'),
                    'course_title': syl.get('course_title', subject),
                    'credits': syl.get('credits', 3),
                    'subject': subject,
                    'source_url': f"https://{syl.get('university', 'unknown').lower().replace(' ', '')}.edu",
                    'type': 'ai_generated_realistic',
                    'units': syl.get('units', []),
                    'objectives': [f"Understand {subject} concepts", f"Apply {subject} techniques"],
                    'outcomes': [f"Master {subject} fundamentals"],
                    'textbooks': [f"{subject} - Standard Textbook"]
                }
                formatted_syllabi.append(formatted)
            
            print(f"✅ Generated {len(formatted_syllabi)} realistic Indian university syllabi using Groq AI")
            return formatted_syllabi
            
        except Exception as e:
            print(f"❌ Error generating syllabi with Groq: {e}")
            print("Trying Gemini as fallback...")
            
            # Try Gemini as fallback
            try:
                if self.gemini_model:
                    response = self.gemini_model.generate_content(prompt)
                    response_text = response.text
                    
                    if "```json" in response_text:
                        response_text = response_text.split("```json")[1].split("```")[0]
                    elif "```" in response_text:
                        response_text = response_text.split("```")[1].split("```")[0]
                    
                    cleaned_text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', response_text.strip())
                    syllabi = json.loads(cleaned_text)
                    
                    formatted_syllabi = []
                    for syl in syllabi:
                        formatted = {
                            'institution': syl.get('university', 'UNKNOWN'),
                            'course_code': syl.get('course_code', 'CS000'),
                            'course_title': syl.get('course_title', subject),
                            'credits': syl.get('credits', 3),
                            'subject': subject,
                            'source_url': f"https://{syl.get('university', 'unknown').lower().replace(' ', '')}.edu",
                            'type': 'ai_generated_realistic',
                            'units': syl.get('units', []),
                            'objectives': [f"Understand {subject} concepts"],
                            'outcomes': [f"Master {subject} fundamentals"],
                            'textbooks': [f"{subject} - Standard Textbook"]
                        }
                        formatted_syllabi.append(formatted)
                    
                    print(f"✅ Generated {len(formatted_syllabi)} realistic syllabi using Gemini fallback")
                    return formatted_syllabi
            except Exception as gemini_error:
                print(f"❌ Gemini fallback also failed: {gemini_error}")
            
            # Final fallback to template
            print("Using template-based fallback...")
            return self._create_fallback_syllabi(subject, num_universities)
    
    def _create_fallback_syllabi(self, subject, num_universities):
        """Fallback syllabi if Gemini fails - generates 5 units with detailed topics"""
        universities = [
            {'name': 'IIT DELHI', 'code': 'CSL201'},
            {'name': 'ANNA UNIVERSITY', 'code': 'CS8392'},
            {'name': 'IIT BOMBAY', 'code': 'CS202'},
            {'name': 'BITS PILANI', 'code': 'CS301'}
        ]
        
        # Subject-specific detailed topics
        subject_lower = subject.lower()
        
        # Define detailed units based on common patterns
        if 'database' in subject_lower or 'dbms' in subject_lower:
            units_template = [
                {
                    'unit_number': 'I',
                    'title': 'Introduction to Database Systems',
                    'topics': [
                        'Database System Concepts and Architecture',
                        'Data Models: Hierarchical, Network, and Relational',
                        'Database Schema and Instances',
                        'Data Independence: Physical and Logical',
                        'Database Languages: DDL, DML, DCL',
                        'Database Users and Administrators',
                        'Three-Schema Architecture',
                        'DBMS Functions and Components'
                    ]
                },
                {
                    'unit_number': 'II',
                    'title': 'Relational Model and SQL',
                    'topics': [
                        'Relational Model Concepts and Constraints',
                        'Keys: Primary, Foreign, Candidate, Super Keys',
                        'Relational Algebra Operations',
                        'SQL: Data Definition and Manipulation',
                        'Aggregate Functions and Grouping',
                        'Nested Queries and Subqueries',
                        'Join Operations: Inner, Outer, Cross Joins',
                        'Views and Indexes in SQL'
                    ]
                },
                {
                    'unit_number': 'III',
                    'title': 'Database Design and Normalization',
                    'topics': [
                        'Entity-Relationship Model and ER Diagrams',
                        'Functional Dependencies and Closure',
                        'Normalization: 1NF, 2NF, 3NF, BCNF',
                        'Multivalued Dependencies and 4NF',
                        'Join Dependencies and 5NF',
                        'Denormalization Techniques',
                        'Schema Refinement and Decomposition',
                        'Database Design Process and Methodology'
                    ]
                },
                {
                    'unit_number': 'IV',
                    'title': 'Transaction Management and Concurrency',
                    'topics': [
                        'Transaction Concepts and ACID Properties',
                        'Transaction States and Operations',
                        'Concurrency Control Techniques',
                        'Lock-Based Protocols: 2PL, Strict 2PL',
                        'Timestamp-Based Protocols',
                        'Deadlock Detection and Prevention',
                        'Recovery Techniques: Log-Based Recovery',
                        'Checkpoint and Shadow Paging'
                    ]
                },
                {
                    'unit_number': 'V',
                    'title': 'Advanced Database Concepts',
                    'topics': [
                        'Query Processing and Optimization',
                        'Indexing: B-Trees and B+ Trees',
                        'Hashing Techniques: Static and Dynamic',
                        'Distributed Database Systems',
                        'NoSQL Databases: Document, Key-Value, Graph',
                        'Data Warehousing and OLAP',
                        'Database Security and Authorization',
                        'Backup and Recovery Strategies'
                    ]
                }
            ]
        elif 'machine learning' in subject_lower or 'ml' in subject_lower:
            units_template = [
                {
                    'unit_number': 'I',
                    'title': 'Introduction to Machine Learning',
                    'topics': [
                        'Machine Learning Paradigms and Applications',
                        'Supervised vs Unsupervised Learning',
                        'Training, Validation, and Test Sets',
                        'Overfitting and Underfitting',
                        'Bias-Variance Tradeoff',
                        'Cross-Validation Techniques',
                        'Performance Metrics and Evaluation',
                        'Feature Engineering and Selection'
                    ]
                },
                {
                    'unit_number': 'II',
                    'title': 'Supervised Learning Algorithms',
                    'topics': [
                        'Linear Regression and Gradient Descent',
                        'Logistic Regression and Classification',
                        'Decision Trees and Entropy',
                        'Random Forests and Ensemble Methods',
                        'Support Vector Machines and Kernels',
                        'K-Nearest Neighbors Algorithm',
                        'Naive Bayes Classifier',
                        'Model Selection and Hyperparameter Tuning'
                    ]
                },
                {
                    'unit_number': 'III',
                    'title': 'Unsupervised Learning',
                    'topics': [
                        'K-Means Clustering Algorithm',
                        'Hierarchical Clustering Methods',
                        'DBSCAN and Density-Based Clustering',
                        'Principal Component Analysis (PCA)',
                        'Dimensionality Reduction Techniques',
                        'Association Rule Mining',
                        'Anomaly Detection Methods',
                        'Gaussian Mixture Models'
                    ]
                },
                {
                    'unit_number': 'IV',
                    'title': 'Neural Networks and Deep Learning',
                    'topics': [
                        'Perceptron and Multi-Layer Networks',
                        'Backpropagation Algorithm',
                        'Activation Functions: Sigmoid, ReLU, Tanh',
                        'Convolutional Neural Networks (CNN)',
                        'Recurrent Neural Networks (RNN)',
                        'Long Short-Term Memory (LSTM)',
                        'Dropout and Regularization',
                        'Batch Normalization Techniques'
                    ]
                },
                {
                    'unit_number': 'V',
                    'title': 'Advanced Topics and Applications',
                    'topics': [
                        'Reinforcement Learning Fundamentals',
                        'Natural Language Processing Basics',
                        'Transfer Learning and Fine-Tuning',
                        'Generative Adversarial Networks (GANs)',
                        'Model Deployment and Production',
                        'Ethics and Bias in Machine Learning',
                        'AutoML and Neural Architecture Search',
                        'Explainable AI and Interpretability'
                    ]
                }
            ]
        else:
            # Generic template for other subjects
            units_template = [
                {
                    'unit_number': 'I',
                    'title': f'Fundamentals of {subject}',
                    'topics': [
                        f'Introduction to {subject} Concepts',
                        f'Historical Development of {subject}',
                        f'Basic Terminology and Definitions',
                        f'Core Principles and Foundations',
                        f'{subject} Architecture and Components',
                        f'Classification and Types',
                        f'Applications and Use Cases',
                        f'Industry Standards and Best Practices'
                    ]
                },
                {
                    'unit_number': 'II',
                    'title': f'Core {subject} Techniques',
                    'topics': [
                        f'Primary Methods and Approaches',
                        f'Algorithms and Procedures',
                        f'Data Structures in {subject}',
                        f'Analysis and Design Patterns',
                        f'Implementation Strategies',
                        f'Optimization Techniques',
                        f'Performance Considerations',
                        f'Common Challenges and Solutions'
                    ]
                },
                {
                    'unit_number': 'III',
                    'title': f'Advanced {subject} Concepts',
                    'topics': [
                        f'Complex {subject} Systems',
                        f'Advanced Algorithms and Methods',
                        f'Theoretical Foundations',
                        f'Mathematical Models',
                        f'Scalability and Efficiency',
                        f'Distributed {subject} Systems',
                        f'Integration Techniques',
                        f'Case Studies and Examples'
                    ]
                },
                {
                    'unit_number': 'IV',
                    'title': f'{subject} Applications',
                    'topics': [
                        f'Real-World {subject} Applications',
                        f'Industry-Specific Solutions',
                        f'Project Design and Planning',
                        f'System Architecture',
                        f'Testing and Validation',
                        f'Deployment Strategies',
                        f'Maintenance and Support',
                        f'Quality Assurance Methods'
                    ]
                },
                {
                    'unit_number': 'V',
                    'title': f'Emerging Trends in {subject}',
                    'topics': [
                        f'Current Research in {subject}',
                        f'Future Directions and Innovations',
                        f'Emerging Technologies',
                        f'Security and Privacy Concerns',
                        f'Ethical Considerations',
                        f'Professional Development',
                        f'Career Opportunities',
                        f'Continuous Learning Resources'
                    ]
                }
            ]
        
        syllabi = []
        for idx, univ in enumerate(universities[:num_universities]):
            # Make each university's syllabus slightly different
            import copy
            units_copy = copy.deepcopy(units_template)
            
            # Vary the topics slightly for each university
            if idx == 1:  # ANNA UNIVERSITY - Add practical focus
                for unit in units_copy:
                    if len(unit['topics']) > 0:
                        unit['topics'][0] = f"Practical {unit['topics'][0]}"
            elif idx == 2:  # IIT BOMBAY - Add research focus
                for unit in units_copy:
                    if len(unit['topics']) > 1:
                        unit['topics'][1] = f"Research in {unit['topics'][1]}"
            elif idx == 3:  # BITS PILANI - Add industry focus
                for unit in units_copy:
                    if len(unit['topics']) > 2:
                        unit['topics'][2] = f"Industry Applications of {unit['topics'][2]}"
            
            syl = {
                'institution': univ['name'],
                'course_code': univ['code'],
                'course_title': subject,
                'credits': 3 + idx,  # Vary credits: 3, 4, 5, 6
                'subject': subject,
                'source_url': f"https://{univ['name'].lower().replace(' ', '')}.edu",
                'type': 'fallback',
                'units': units_copy,
                'objectives': [
                    f"Understand fundamental concepts of {subject}",
                    f"Apply {subject} techniques to solve problems",
                    f"Analyze and design {subject} systems",
                    f"Evaluate different {subject} approaches",
                    f"Develop practical skills in {subject}"
                ],
                'outcomes': [
                    f"Master core {subject} principles",
                    f"Implement {subject} solutions effectively",
                    f"Design robust {subject} systems"
                ],
                'textbooks': [
                    f"{subject} - Comprehensive Guide",
                    f"Fundamentals of {subject}",
                    f"Advanced {subject} Techniques"
                ]
            }
            syllabi.append(syl)
        
        print(f"✅ Generated {len(syllabi)} fallback syllabi with 5 units each")
        for s in syllabi:
            print(f"   - {s['institution']}: {len(s['units'])} units")
        
        return syllabi


# Test function
if __name__ == "__main__":
    generator = RealSyllabusGenerator()
    syllabi = generator.generate_indian_university_syllabi("Object Oriented Programming")
    
    print(f"\n✅ Generated {len(syllabi)} syllabi")
    for syl in syllabi:
        print(f"\n{syl['institution']} - {syl['course_code']}")
        print(f"  Units: {len(syl['units'])}")
        for unit in syl['units']:
            print(f"    Unit {unit['unit_number']}: {len(unit.get('topics', []))} topics")
