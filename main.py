import csv
import threading
import sys
import random
import re

# Function to get user input with timeout
class InputWithTimeout(threading.Thread):
    def __init__(self, prompt, timeout):
        super().__init__()
        self.prompt = prompt
        self.timeout = timeout
        self.answer = None

    def run(self):
        try:
            self.answer = input(self.prompt)
        except Exception:
            self.answer = None

def ask_question_with_timeout(question, timeout=30):
    input_thread = InputWithTimeout(f"{question}\nYour answer: ", timeout)
    input_thread.start()
    input_thread.join(timeout)
    if input_thread.is_alive():
        print("\nTime's up! Moving to the next question.")
        return ""
    return input_thread.answer if input_thread.answer is not None else ""

def extract_key_terms(text):
    """Extract key terms from text, removing common stop words"""
    stop_words = {
        'the','a','an','and','or','but','in','on','at','to','for','of','with','by',
        'is','are','was','were','be','been','being','have','has','had','do','does',
        'did','will','would','could','should','may','might','can','this','that',
        'these','those','i','you','he','she','it','we','they','me','him','her',
        'us','them'
    }
    
    # Convert to lowercase and split into words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Filter out stop words and short words (less than 3 characters)
    key_terms = [word for word in words if word not in stop_words and len(word) >= 3]
    
    return set(key_terms)

def rate_answer(user_answer, correct_answer):
    """Rate the user's answer with strict scoring:
       - Exact match = 5
       - Relevant keywords (≥3) = 3
       - Relevant keywords (1–2) = 2
       - Otherwise = 0
    """
    if not user_answer or user_answer.strip() == "":
        return 0, "No answer provided"

    user_answer = user_answer.strip().lower()
    correct_answer = correct_answer.strip().lower()

    # Extract key terms
    user_terms = extract_key_terms(user_answer)
    correct_terms = extract_key_terms(correct_answer)

    # Exact match → full score
    if user_answer == correct_answer:
        return 5, "Correct - Exact match"

    # Check keyword matches
    matched_terms = user_terms.intersection(correct_terms)
    matched_count = len(matched_terms)

    if matched_count >= 3:
        return 3, f"Partially Correct - Contains {matched_count} key terms"
    elif matched_count >= 1:
        return 2, f"Partially Correct - Contains {matched_count} key term(s)"
    else:
        return 0, "Wrong - No relevant keywords"

def main():
    questions = []
    question_numbers = []
    correct_answers = []
    categories = []
    difficulties = []
    
    # Read questions and answers from CSV
    try:
        with open('Software_questions.csv', 'r', newline='', encoding='latin1') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None)  # Skip header row
            for row in reader:
                if row and len(row) >= 3:
                    question_numbers.append(row[0])  # Store question number
                    questions.append(row[1])  # Store question text
                    correct_answers.append(row[2])  # Store correct answer
                    categories.append(row[3] if len(row) > 3 else "Unknown")  # Store category
                    difficulties.append(row[4] if len(row) > 4 else "Unknown")  # Store difficulty
    except FileNotFoundError:
        print("Software_questions.csv not found. Please make sure the file exists in the same directory.")
        sys.exit(1)

    # Randomly select 10 questions with their numbers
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
    
    print(f"Loaded {len(questions)} questions. Randomly selected {len(selected_questions)} questions.\n")
    
    # Store answers with question numbers
    answers_with_numbers = []
    for idx, (question, q_num) in enumerate(zip(selected_questions, selected_numbers), 1):
        print(f"Question {idx} (Dataset #: {q_num}):")
        answer = ask_question_with_timeout(question, timeout=60)
        answers_with_numbers.append((q_num, answer))

    print("\n" + "="*80)
    print("ANSWER VERIFICATION AND RATING RESULTS")
    print("="*80)
    
    total_score = 0
    total_questions = len(answers_with_numbers)
    
    for i, (q_num, user_answer) in enumerate(answers_with_numbers):
        # Find the corresponding correct answer
        correct_answer_idx = selected_numbers.index(q_num)
        correct_answer = selected_correct_answers[correct_answer_idx]
        category = selected_categories[correct_answer_idx]
        difficulty = selected_difficulties[correct_answer_idx]
        
        # Rate the answer
        score, feedback = rate_answer(user_answer, correct_answer)
        total_score += score
        
        print(f"\nQuestion {i+1} (Dataset Q{q_num}) - {category} ({difficulty})")
        print(f"Your Answer: {user_answer}")
        print(f"Correct Answer: {correct_answer}")
        print(f"Rating: {score}/5 - {feedback}")
        print("-" * 60)
    
    # Calculate overall performance
    average_score = total_score / total_questions if total_questions > 0 else 0
    percentage = (total_score / (total_questions * 5)) * 100 if total_questions > 0 else 0
    
    print(f"\n" + "="*80)
    print("OVERALL PERFORMANCE SUMMARY")
    print("="*80)
    print(f"Total Questions: {total_questions}")
    print(f"Total Score: {total_score}/{total_questions * 5}")
    print(f"Average Score: {average_score:.2f}/5")
    print(f"Percentage: {percentage:.1f}%")
    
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
    
    print(f"Performance Level: {performance_level}")

if __name__ == "__main__":
    main()
