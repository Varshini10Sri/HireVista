from flask import Flask, render_template, request, jsonify, session # type: ignore
import csv
import random
from difflib import SequenceMatcher
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a secure secret key

def calculate_similarity(answer1, answer2):
    """Calculate similarity between two answers using SequenceMatcher"""
    if not answer1 or not answer2:
        return 0.0
    return SequenceMatcher(None, answer1.lower().strip(), answer2.lower().strip()).ratio()

def rate_answer(user_answer, correct_answer):
    """Rate the user's answer based on similarity to correct answer"""
    if not user_answer or user_answer.strip() == "":
        return 0, "No answer provided"
    
    similarity = calculate_similarity(user_answer, correct_answer)
    
    if similarity >= 0.8:
        return 5, "Excellent - Very close to the correct answer"
    elif similarity >= 0.6:
        return 4, "Good - Shows good understanding"
    elif similarity >= 0.4:
        return 3, "Fair - Some relevant points mentioned"
    elif similarity >= 0.2:
        return 2, "Poor - Limited understanding shown"
    else:
        return 1, "Very Poor - Answer doesn't match the question"

def load_questions():
    """Load questions from CSV file"""
    questions = []
    question_numbers = []
    correct_answers = []
    categories = []
    difficulties = []
    
    try:
        with open('Software_questions.csv', 'r', newline='', encoding='latin1') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None)  # Skip header row
            for row in reader:
                if row and len(row) >= 3:
                    question_numbers.append(row[0])
                    questions.append(row[1])
                    correct_answers.append(row[2])
                    categories.append(row[3] if len(row) > 3 else "Unknown")
                    difficulties.append(row[4] if len(row) > 4 else "Unknown")
    except FileNotFoundError:
        return [], [], [], [], []
    
    return questions, question_numbers, correct_answers, categories, difficulties

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_quiz')
def start_quiz():
    questions, question_numbers, correct_answers, categories, difficulties = load_questions()
    
    if not questions:
        return jsonify({'error': 'No questions found in the dataset'})
    
    # Randomly select 10 questions
    if len(questions) >= 10:
        indices = random.sample(range(len(questions)), 10)
        selected_questions = [questions[i] for i in indices]
        selected_numbers = [question_numbers[i] for i in indices]
        selected_correct_answers = [correct_answers[i] for i in indices]
        selected_categories = [categories[i] for i in indices]
        selected_difficulties = [difficulties[i] for i in indices]
    else:
        selected_questions = questions
        selected_numbers = question_numbers
        selected_correct_answers = correct_answers
        selected_categories = categories
        selected_difficulties = difficulties
    
    # Store quiz data in session
    session['quiz_data'] = {
        'questions': selected_questions,
        'numbers': selected_numbers,
        'correct_answers': selected_correct_answers,
        'categories': selected_categories,
        'difficulties': selected_difficulties
    }
    
    return jsonify({
        'total_questions': len(selected_questions),
        'questions': selected_questions,
        'numbers': selected_numbers,
        'categories': selected_categories,
        'difficulties': selected_difficulties
    })

@app.route('/submit_answers', methods=['POST'])
def submit_answers():
    data = request.get_json()
    user_answers = data.get('answers', [])
    
    if 'quiz_data' not in session:
        return jsonify({'error': 'No active quiz session'})
    
    quiz_data = session['quiz_data']
    correct_answers = quiz_data['correct_answers']
    numbers = quiz_data['numbers']
    categories = quiz_data['categories']
    difficulties = quiz_data['difficulties']
    
    results = []
    total_score = 0
    
    for i, (user_answer, correct_answer, q_num, category, difficulty) in enumerate(
        zip(user_answers, correct_answers, numbers, categories, difficulties)
    ):
        score, feedback = rate_answer(user_answer, correct_answer)
        total_score += score
        
        results.append({
            'question_number': i + 1,
            'dataset_number': q_num,
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'score': score,
            'feedback': feedback,
            'category': category,
            'difficulty': difficulty
        })
    
    # Calculate overall performance
    total_questions = len(results)
    average_score = total_score / total_questions if total_questions > 0 else 0
    percentage = (total_score / (total_questions * 5)) * 100 if total_questions > 0 else 0
    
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
        'summary': {
            'total_questions': total_questions,
            'total_score': total_score,
            'max_possible_score': total_questions * 5,
            'average_score': round(average_score, 2),
            'percentage': round(percentage, 1),
            'performance_level': performance_level
        }
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
