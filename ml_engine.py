"""
ML Engine for MediPredict
Contains all AI/ML logic for symptom analysis and biomarker evaluation
"""

from typing import List, Dict, Tuple

class SymptomAnalyzer:
    """
    Rule-based symptom analyzer using weighted matching
    Analyzes symptoms and predicts possible health conditions
    """
    
    def __init__(self):
        """
        Initialize symptom analyzer with medical knowledge base
        This is a simplified rule-based system for demonstration
        """
        # Knowledge base: condition -> (symptoms, weights)
        # Higher weight = more indicative of the condition
        self.knowledge_base = {
            'Common Cold': {
                'symptoms': ['runny_nose', 'sore_throat', 'cough', 'sneezing', 'mild_fever', 'fatigue'],
                'weights': [0.9, 0.8, 0.7, 0.9, 0.6, 0.5]
            },
            'Influenza (Flu)': {
                'symptoms': ['high_fever', 'body_aches', 'fatigue', 'cough', 'headache', 'chills'],
                'weights': [0.9, 0.9, 0.8, 0.7, 0.7, 0.8]
            },
            'Migraine': {
                'symptoms': ['severe_headache', 'nausea', 'light_sensitivity', 'visual_disturbances', 'vomiting'],
                'weights': [1.0, 0.7, 0.8, 0.6, 0.6]
            },
            'Gastritis': {
                'symptoms': ['stomach_pain', 'nausea', 'vomiting', 'loss_of_appetite', 'bloating', 'indigestion'],
                'weights': [0.9, 0.7, 0.6, 0.6, 0.7, 0.8]
            },
            'Allergic Rhinitis': {
                'symptoms': ['runny_nose', 'sneezing', 'itchy_eyes', 'nasal_congestion', 'postnasal_drip'],
                'weights': [0.9, 0.9, 0.8, 0.8, 0.7]
            },
            'Bronchitis': {
                'symptoms': ['persistent_cough', 'chest_discomfort', 'fatigue', 'shortness_of_breath', 'mucus_production'],
                'weights': [0.9, 0.8, 0.6, 0.7, 0.9]
            },
            'Anxiety Disorder': {
                'symptoms': ['excessive_worry', 'restlessness', 'difficulty_concentrating', 'rapid_heartbeat', 'sweating', 'insomnia'],
                'weights': [0.9, 0.8, 0.7, 0.7, 0.6, 0.8]
            },
            'Hypertension': {
                'symptoms': ['headache', 'dizziness', 'blurred_vision', 'chest_pain', 'shortness_of_breath'],
                'weights': [0.6, 0.7, 0.6, 0.8, 0.7]
            },
            'Type 2 Diabetes': {
                'symptoms': ['increased_thirst', 'frequent_urination', 'fatigue', 'blurred_vision', 'slow_healing', 'numbness'],
                'weights': [0.9, 0.9, 0.7, 0.7, 0.6, 0.7]
            },
            'Depression': {
                'symptoms': ['persistent_sadness', 'loss_of_interest', 'fatigue', 'sleep_changes', 'appetite_changes', 'difficulty_concentrating'],
                'weights': [0.9, 0.9, 0.7, 0.8, 0.7, 0.7]
            }
        }
        
        # Condition explanations
        self.explanations = {
            'Common Cold': 'A viral infection affecting the upper respiratory tract. Usually mild and self-limiting.',
            'Influenza (Flu)': 'A contagious respiratory illness caused by influenza viruses. More severe than common cold.',
            'Migraine': 'A neurological condition characterized by intense, debilitating headaches.',
            'Gastritis': 'Inflammation of the stomach lining that can cause digestive discomfort.',
            'Allergic Rhinitis': 'An allergic response causing inflammation of the nasal passages.',
            'Bronchitis': 'Inflammation of the bronchial tubes, often following a respiratory infection.',
            'Anxiety Disorder': 'A mental health condition characterized by excessive worry and fear.',
            'Hypertension': 'High blood pressure that can lead to serious health complications if untreated.',
            'Type 2 Diabetes': 'A chronic condition affecting how the body processes blood sugar.',
            'Depression': 'A mood disorder causing persistent feelings of sadness and loss of interest.'
        }
        
        # Recommendations for each condition
        self.recommendations = {
            'Common Cold': 'Rest, stay hydrated, and use over-the-counter symptom relief. Consult a doctor if symptoms persist beyond 10 days.',
            'Influenza (Flu)': 'Rest, stay hydrated, and consider antiviral medication if within 48 hours of symptom onset. Seek medical attention if symptoms worsen.',
            'Migraine': 'Rest in a quiet, dark room. Over-the-counter pain relievers may help. Consult a neurologist for chronic migraines.',
            'Gastritis': 'Avoid spicy and acidic foods. Consider antacids. Consult a gastroenterologist if symptoms persist.',
            'Allergic Rhinitis': 'Avoid allergens, use antihistamines, and consider seeing an allergist for testing and treatment.',
            'Bronchitis': 'Rest, stay hydrated, and use a humidifier. Avoid smoking. See a doctor if symptoms worsen or persist beyond 3 weeks.',
            'Anxiety Disorder': 'Consider therapy (CBT), stress management techniques, and exercise. Consult a mental health professional.',
            'Hypertension': 'Monitor blood pressure regularly, reduce salt intake, exercise, and consult a cardiologist for medication if needed.',
            'Type 2 Diabetes': 'Monitor blood sugar, maintain a healthy diet, exercise regularly, and work with an endocrinologist for management.',
            'Depression': 'Seek professional help from a therapist or psychiatrist. Exercise and social support can also help.'
        }
    
    def analyze(self, symptoms: List[str]) -> Dict:
        """
        Analyze symptoms and return predictions
        
        Args:
            symptoms (List[str]): List of symptom identifiers
            
        Returns:
            Dict: Analysis results with predictions
        """
        if len(symptoms) < 3:
            return {
                'success': False,
                'message': 'Please select at least 3 symptoms for accurate analysis'
            }
        
        # Calculate match scores for each condition
        predictions = []
        
        for condition, data in self.knowledge_base.items():
            score = self._calculate_match_score(symptoms, data['symptoms'], data['weights'])
            
            if score > 0:  # Only include if there's some match
                predictions.append({
                    'condition': condition,
                    'probability': round(score, 3),
                    'explanation': self.explanations.get(condition, 'No explanation available'),
                    'recommendation': self.recommendations.get(condition, 'Consult a healthcare professional')
                })
        
        # Sort by probability (highest first)
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        
        return {
            'success': True,
            'predictions': predictions,
            'analyzed_symptoms': symptoms,
            'total_conditions_checked': len(self.knowledge_base)
        }
    
    def _calculate_match_score(self, user_symptoms: List[str], condition_symptoms: List[str], 
                               weights: List[float]) -> float:
        """
        Calculate weighted match score between user symptoms and condition
        
        Args:
            user_symptoms: Symptoms reported by user
            condition_symptoms: Known symptoms for a condition
            weights: Importance weights for each symptom
            
        Returns:
            float: Match score between 0 and 1
        """
        if not condition_symptoms:
            return 0.0
        
        total_weight = sum(weights)
        matched_weight = 0.0
        
        for symptom, weight in zip(condition_symptoms, weights):
            if symptom in user_symptoms:
                matched_weight += weight
        
        # Normalize score to 0-1 range
        score = matched_weight / total_weight if total_weight > 0 else 0.0
        
        # Apply penalty for missing key symptoms
        coverage = len(set(user_symptoms) & set(condition_symptoms)) / len(condition_symptoms)
        score = score * (0.5 + 0.5 * coverage)  # Blend match quality with coverage
        
        return min(score, 1.0)  # Cap at 1.0


class BiomarkerAnalyzer:
    """
    Biomarker analyzer for evaluating lab test results
    Provides health status and recommendations based on biomarker values
    """
    
    def __init__(self):
        """
        Initialize biomarker analyzer with reference ranges
        """
        # Reference ranges for different biomarkers
        self.reference_ranges = {
            'diabetes': {
                'hba1c': {'optimal': (4.0, 5.6), 'warning': (5.7, 6.4), 'critical': (6.5, 20), 'unit': '%'},
                'fasting_glucose': {'optimal': (70, 100), 'warning': (100, 125), 'critical': (126, 500), 'unit': 'mg/dL'},
                'insulin': {'optimal': (2.6, 24.9), 'warning': (25, 30), 'critical': (31, 100), 'unit': 'µU/mL'}
            },
            'thyroid': {
                'tsh': {'optimal': (0.4, 4.0), 'warning': (4.1, 10), 'critical': (10, 20), 'unit': 'mIU/L'},
                't3': {'optimal': (80, 200), 'warning': (50, 79), 'critical': (0, 49), 'unit': 'ng/dL'},
                't4': {'optimal': (4.5, 12.5), 'warning': (2, 4.4), 'critical': (0, 1.9), 'unit': 'µg/dL'}
            },
            'cardiovascular': {
                'cholesterol': {'optimal': (0, 200), 'warning': (200, 239), 'critical': (240, 400), 'unit': 'mg/dL'},
                'ldl': {'optimal': (0, 100), 'warning': (100, 159), 'critical': (160, 300), 'unit': 'mg/dL'},
                'hdl': {'optimal': (40, 100), 'warning': (35, 39), 'critical': (0, 34), 'unit': 'mg/dL'},
                'triglycerides': {'optimal': (0, 150), 'warning': (150, 199), 'critical': (200, 500), 'unit': 'mg/dL'}
            }
        }
    
    def analyze(self, health_issue: str, biomarkers: Dict[str, float]) -> Dict:
        """
        Analyze biomarkers and return health assessment
        
        Args:
            health_issue (str): Type of health issue (diabetes, thyroid, cardiovascular)
            biomarkers (Dict[str, float]): Dictionary of biomarker values
            
        Returns:
            Dict: Analysis results with health status and recommendations
        """
        if health_issue not in self.reference_ranges:
            return {
                'success': False,
                'message': f'Unknown health issue: {health_issue}'
            }
        
        ranges = self.reference_ranges[health_issue]
        results = {}
        critical_count = 0
        warning_count = 0
        
        # Analyze each biomarker
        for marker, value in biomarkers.items():
            if marker not in ranges:
                continue
            
            marker_ranges = ranges[marker]
            status, message = self._evaluate_biomarker(value, marker_ranges)
            
            results[marker] = f"{value} {marker_ranges['unit']} - {message}"
            
            if status == 'critical':
                critical_count += 1
            elif status == 'warning':
                warning_count += 1
        
        # Determine overall health status
        if critical_count > 0:
            health_status = 'critical'
            summary = f'⚠️ Critical: {critical_count} biomarker(s) require immediate medical attention.'
        elif warning_count > 0:
            health_status = 'warning'
            summary = f'⚠ Warning: {warning_count} biomarker(s) are outside optimal range.'
        else:
            health_status = 'good'
            summary = '✓ All biomarkers are within optimal ranges.'
        
        # Generate recommendations
        recommendations = self._generate_recommendations(health_issue, health_status, biomarkers, ranges)
        
        return {
            'success': True,
            'health_issue': health_issue,
            'health_status': health_status,
            'summary': summary,
            'details': results,
            'recommendations': recommendations
        }
    
    def _evaluate_biomarker(self, value: float, ranges: Dict) -> Tuple[str, str]:
        """
        Evaluate a single biomarker value
        
        Args:
            value: Biomarker value
            ranges: Reference ranges dictionary
            
        Returns:
            Tuple[str, str]: (status, message)
        """
        optimal_min, optimal_max = ranges['optimal']
        warning_min, warning_max = ranges.get('warning', (0, 0))
        
        if optimal_min <= value <= optimal_max:
            return 'optimal', 'Optimal range ✓'
        elif warning_min <= value <= warning_max:
            if value < optimal_min:
                return 'warning', 'Below optimal range ⚠'
            else:
                return 'warning', 'Above optimal range ⚠'
        else:
            if value < optimal_min:
                return 'critical', 'Critically low ⚠️'
            else:
                return 'critical', 'Critically high ⚠️'
    
    def _generate_recommendations(self, health_issue: str, status: str, 
                                 biomarkers: Dict, ranges: Dict) -> List[str]:
        """
        Generate personalized recommendations based on analysis
        
        Args:
            health_issue: Type of health issue
            status: Overall health status
            biomarkers: Biomarker values
            ranges: Reference ranges
            
        Returns:
            List[str]: List of recommendations
        """
        recommendations = []
        
        # General recommendations based on health issue
        general_recommendations = {
            'diabetes': {
                'critical': [
                    'Consult an endocrinologist immediately',
                    'Monitor blood sugar levels daily',
                    'Review diet with a nutritionist',
                    'Increase physical activity gradually'
                ],
                'warning': [
                    'Schedule a check-up with your doctor',
                    'Monitor blood sugar regularly',
                    'Reduce refined carbohydrate intake',
                    'Maintain a healthy weight'
                ],
                'good': [
                    'Continue current lifestyle habits',
                    'Regular check-ups every 6 months',
                    'Maintain balanced diet and exercise'
                ]
            },
            'thyroid': {
                'critical': [
                    'Consult an endocrinologist immediately',
                    'Follow up with thyroid function tests',
                    'Discuss medication adjustments if applicable'
                ],
                'warning': [
                    'Schedule thyroid function re-test in 3 months',
                    'Ensure adequate iodine intake',
                    'Monitor for symptoms of thyroid dysfunction'
                ],
                'good': [
                    'Continue current management',
                    'Annual thyroid screening recommended',
                    'Maintain healthy lifestyle'
                ]
            },
            'cardiovascular': {
                'critical': [
                    'Consult a cardiologist immediately',
                    'Reduce saturated fat and trans fat intake',
                    'Start or increase aerobic exercise',
                    'Consider statin therapy (consult doctor)'
                ],
                'warning': [
                    'Schedule cardiology check-up',
                    'Adopt heart-healthy diet (Mediterranean diet)',
                    'Increase physical activity to 150 min/week',
                    'Monitor blood pressure regularly'
                ],
                'good': [
                    'Maintain current healthy habits',
                    'Continue regular exercise',
                    'Annual cardiovascular screening'
                ]
            }
        }
        
        recommendations = general_recommendations.get(health_issue, {}).get(status, [])
        
        # Add specific biomarker recommendations
        if status != 'good':
            recommendations.append('Download this report and share with your healthcare provider')
        
        return recommendations
