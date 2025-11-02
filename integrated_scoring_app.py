#!/usr/bin/env python3
"""
Integrated Flask App with Enhanced Scoring System
This shows how to integrate the keyword-based scoring with your existing Flask app
"""

from flask import Flask, render_template, request, jsonify, session
import csv
import random
import json
from enhanced_scoring_system import EnhancedAnswerScorer

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Initialize the enhanced scorer
scorer = EnhancedAnswerScorer("complete_answer_keys.json")

def load_questions_from_csv():
    """Load questions from CSV files and create question mapping"""
    questions_data = {}
    
    # Load software engineering questions
    try:
        with open('Software_questions.csv', 'r', newline='', encoding='latin1') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None)  # Skip header
            for row in reader:
                if row and len(row) >= 3:
                    q_num = row[0]
                    question = row[1]
                    answer = row[2]
                    category = row[3] if len(row) > 3 else "General"
                    difficulty = row[4] if len(row) > 4 else "Medium"
                    
                    questions_data[f"se_{q_num}"] = {
                        "question": question,
                        "answer": answer,
                        "category": category,
                        "difficulty": difficulty,
                        "domain": "software_engineering",
                        "question_id": q_num
                    }
    except FileNotFoundError:
        print("Software_questions.csv not found")
    
    # Load data science questions
    try:
        with open('data_science_questions.csv', 'r', newline='', encoding='latin1') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None)  # Skip header
            for row in reader:
                if row and len(row) >= 3:
                    q_num = len(questions_data) + 1  # Generate unique ID
                    question = row[0]
                    answer = row[1]
                    difficulty = row[2] if len(row) > 2 else "Easy"
                    
                    questions_data[f"ds_{q_num}"] = {
                        "question": question,
                        "answer": answer,
                        "category": "Data Science",
                        "difficulty": difficulty,
                        "domain": "data_science",
                        "question_id": str(q_num)
                    }
    except FileNotFoundError:
        print("data_science_questions.csv not found")
    
    return questions_data

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/start_quiz')
def start_quiz():
    """Start a new quiz with random questions"""
    questions_data = load_questions_from_csv()
    
    if not questions_data:
        return jsonify({'error': 'No questions available'})
    
    # Select random questions
    question_keys = list(questions_data.keys())
    selected_keys = random.sample(question_keys, min(10, len(question_keys)))
    
    selected_questions = []
    for key in selected_keys:
        q_data = questions_data[key]
        selected_questions.append({
            'id': key,
            'question': q_data['question'],
            'category': q_data['category'],
            'difficulty': q_data['difficulty'],
            'domain': q_data['domain'],
            'question_id': q_data['question_id']
        })
    
    # Store in session
    session['quiz_data'] = {
        'questions': selected_questions,
        'started_at': str(random.randint(1000, 9999))  # Simple session ID
    }
    
    return jsonify({
        'questions': selected_questions,
        'total_questions': len(selected_questions)
    })

@app.route('/submit_answers', methods=['POST'])
def submit_answers():
    """Submit and evaluate answers using enhanced scoring"""
    data = request.get_json()
    user_answers = data.get('answers', [])
    
    if 'quiz_data' not in session:
        return jsonify({'error': 'No active quiz session'})
    
    quiz_data = session['quiz_data']
    questions = quiz_data['questions']
    
    results = []
    total_score = 0
    
    for i, (question_data, user_answer) in enumerate(zip(questions, user_answers)):
        question_id = question_data['question_id']
        domain = question_data['domain']
        
        # Use enhanced scoring system
        evaluation = scorer.evaluate_answer(question_id, user_answer, domain)
        
        results.append({
            'question_number': i + 1,
            'question_id': question_id,
            'question': question_data['question'],
            'user_answer': user_answer,
            'score': evaluation['score'],
            'feedback': evaluation['feedback'],
            'category': question_data['category'],
            'difficulty': question_data['difficulty'],
            'matched_keywords': evaluation['analysis'].get('matched_keywords', []),
            'missing_essential': evaluation['analysis'].get('essential_missing', [])
        })
        
        total_score += evaluation['score']
    
    # Calculate overall performance
    total_questions = len(results)
    average_score = total_score / total_questions if total_questions > 0 else 0
    percentage = average_score
    
    # Performance level
    if percentage >= 90:
        performance_level = "Outstanding"
    elif percentage >= 80:
        performance_level = "Excellent"
    elif percentage >= 70:
        performance_level = "Good"
    elif percentage >= 60:
        performance_level = "Satisfactory"
    elif percentage >= 50:
        performance_level = "Needs Improvement"
    else:
        performance_level = "Poor"
    
    return jsonify({
        'results': results,
        'total_questions': total_questions,
        'total_score': total_score,
        'average_score': average_score,
        'percentage': percentage,
        'performance_level': performance_level,
        'scoring_method': 'Enhanced Keyword Matching'
    })

@app.route('/test_scoring', methods=['POST'])
def test_scoring():
    """Test endpoint for individual answer scoring"""
    data = request.get_json()
    question_id = data.get('question_id', '1')
    user_answer = data.get('answer', '')
    domain = data.get('domain', 'software_engineering')
    
    evaluation = scorer.evaluate_answer(question_id, user_answer, domain)
    
    return jsonify({
        'question_id': question_id,
        'question': evaluation['question'],
        'user_answer': user_answer,
        'score': evaluation['score'],
        'feedback': evaluation['feedback'],
        'analysis': evaluation['analysis'],
        'category': evaluation['category'],
        'difficulty': evaluation['difficulty']
    })

if __name__ == '__main__':
    print("Starting Enhanced Scoring Flask App...")
    print("Available endpoints:")
    print("- GET  / : Main page")
    print("- GET  /start_quiz : Start new quiz")
    print("- POST /submit_answers : Submit answers for evaluation")
    print("- POST /test_scoring : Test individual answer scoring")
    print("\nThe app uses enhanced keyword-based scoring with answer keys from JSON!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
