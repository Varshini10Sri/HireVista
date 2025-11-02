import json
import re
from difflib import SequenceMatcher
from typing import Dict, List, Tuple, Any

class EnhancedAnswerScorer:
    def __init__(self, answer_keys_file: str = "answer_keys.json"):
        """Initialize the scorer with answer keys from JSON file"""
        self.answer_keys = self.load_answer_keys(answer_keys_file)
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
    
    def load_answer_keys(self, file_path: str) -> Dict[str, Any]:
        """Load answer keys from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f"Error: {file_path} not found!")
            return {}
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON in {file_path}")
            return {}
    
    def extract_keywords(self, text: str) -> set:
        """Extract meaningful keywords from text, removing stop words"""
        if not text:
            return set()
        
        # Convert to lowercase and extract words
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out stop words and short words
        keywords = {
            word for word in words 
            if word not in self.stop_words and len(word) > 2
        }
        
        return keywords
    
    def calculate_keyword_score(self, user_answer: str, answer_key: Dict[str, Any]) -> Tuple[int, str, Dict[str, Any]]:
        """
        Calculate score based on keyword matching with detailed analysis
        
        Returns:
            - score (0-100)
            - feedback message
            - detailed analysis
        """
        if not user_answer or not user_answer.strip():
            return 0, "No answer provided", {"matched_keywords": [], "essential_missing": [], "total_keywords": 0}
        
        # Extract keywords from user answer
        user_keywords = self.extract_keywords(user_answer)
        
        # Get answer key data
        all_keywords = set(answer_key.get("answer_keywords", []))
        essential_keywords = set(answer_key.get("essential_keywords", []))
        
        # Find matched keywords
        matched_keywords = user_keywords.intersection(all_keywords)
        matched_essential = user_keywords.intersection(essential_keywords)
        
        # Calculate scores
        total_keywords = len(all_keywords)
        essential_count = len(essential_keywords)
        matched_count = len(matched_keywords)
        matched_essential_count = len(matched_essential)
        
        # Scoring logic
        if matched_count == 0:
            score = 0
            feedback = "No relevant keywords found in your answer"
        elif matched_essential_count == essential_count:
            # All essential keywords present
            if matched_count == total_keywords:
                score = 100
                feedback = "Excellent! All keywords present, including essential ones"
            else:
                score = min(90, 70 + (matched_count - essential_count) * 2)
                feedback = f"Great! All essential keywords present plus {matched_count - essential_count} additional keywords"
        elif matched_essential_count > 0:
            # Some essential keywords present
            essential_score = (matched_essential_count / essential_count) * 60
            additional_score = min(30, (matched_count - matched_essential_count) * 3)
            score = int(essential_score + additional_score)
            feedback = f"Good! {matched_essential_count}/{essential_count} essential keywords present, plus {matched_count - matched_essential_count} additional keywords"
        else:
            # No essential keywords, but some other keywords
            score = min(40, matched_count * 5)
            feedback = f"Partial credit: {matched_count} keywords found but missing essential concepts"
        
        # Detailed analysis
        analysis = {
            "matched_keywords": list(matched_keywords),
            "essential_missing": list(essential_keywords - matched_essential),
            "total_keywords": total_keywords,
            "matched_count": matched_count,
            "essential_count": essential_count,
            "matched_essential_count": matched_essential_count,
            "user_keywords": list(user_keywords),
            "all_keywords": list(all_keywords)
        }
        
        return score, feedback, analysis
    
    def evaluate_answer(self, question_id: str, user_answer: str, domain: str = "software_engineering") -> Dict[str, Any]:
        """
        Evaluate a single answer against the answer key
        
        Args:
            question_id: ID of the question
            user_answer: User's answer
            domain: Domain (software_engineering, data_science, etc.)
        
        Returns:
            Dictionary with score, feedback, and analysis
        """
        if domain not in self.answer_keys:
            return {
                "score": 0,
                "feedback": f"Domain '{domain}' not found in answer keys",
                "analysis": {},
                "question": "Unknown question"
            }
        
        if question_id not in self.answer_keys[domain]:
            return {
                "score": 0,
                "feedback": f"Question ID '{question_id}' not found in {domain}",
                "analysis": {},
                "question": "Unknown question"
            }
        
        answer_key = self.answer_keys[domain][question_id]
        question_text = answer_key.get("question", "Unknown question")
        
        score, feedback, analysis = self.calculate_keyword_score(user_answer, answer_key)
        
        return {
            "question_id": question_id,
            "question": question_text,
            "score": score,
            "feedback": feedback,
            "analysis": analysis,
            "category": answer_key.get("category", "Unknown"),
            "difficulty": answer_key.get("difficulty", "Unknown")
        }
    
    def evaluate_multiple_answers(self, answers: List[Dict[str, str]], domain: str = "software_engineering") -> Dict[str, Any]:
        """
        Evaluate multiple answers
        
        Args:
            answers: List of dictionaries with 'question_id' and 'answer'
            domain: Domain to evaluate against
        
        Returns:
            Dictionary with overall results and individual evaluations
        """
        results = []
        total_score = 0
        
        for answer_data in answers:
            question_id = answer_data.get("question_id", "")
            user_answer = answer_data.get("answer", "")
            
            evaluation = self.evaluate_answer(question_id, user_answer, domain)
            results.append(evaluation)
            total_score += evaluation["score"]
        
        # Calculate overall statistics
        total_questions = len(results)
        average_score = total_score / total_questions if total_questions > 0 else 0
        
        # Performance level
        if average_score >= 90:
            performance_level = "Outstanding"
        elif average_score >= 80:
            performance_level = "Excellent"
        elif average_score >= 70:
            performance_level = "Good"
        elif average_score >= 60:
            performance_level = "Satisfactory"
        elif average_score >= 50:
            performance_level = "Needs Improvement"
        else:
            performance_level = "Poor"
        
        return {
            "individual_results": results,
            "overall_score": average_score,
            "total_score": total_score,
            "total_questions": total_questions,
            "performance_level": performance_level,
            "domain": domain
        }

def main():
    """Demo function to test the enhanced scoring system"""
    scorer = EnhancedAnswerScorer()
    
    # Test cases
    test_answers = [
        {
            "question_id": "1",
            "answer": "Compilation converts source code to machine code creating an executable file, while interpretation executes code line by line without creating an executable."
        },
        {
            "question_id": "2", 
            "answer": "Polymorphism allows different objects to be treated as the same type, enabling method overriding."
        },
        {
            "question_id": "3",
            "answer": "Encapsulation is bundling data and methods together in a class, with private data and public methods."
        }
    ]
    
    print("=== Enhanced Answer Scoring System Demo ===\n")
    
    # Test individual answers
    for answer_data in test_answers:
        result = scorer.evaluate_answer(answer_data["question_id"], answer_data["answer"])
        
        print(f"Question: {result['question']}")
        print(f"Your Answer: {answer_data['answer']}")
        print(f"Score: {result['score']}/100")
        print(f"Feedback: {result['feedback']}")
        print(f"Matched Keywords: {', '.join(result['analysis'].get('matched_keywords', []))}")
        print(f"Missing Essential: {', '.join(result['analysis'].get('essential_missing', []))}")
        print("-" * 80)
    
    # Test multiple answers
    print("\n=== Overall Evaluation ===")
    overall_result = scorer.evaluate_multiple_answers(test_answers)
    
    print(f"Overall Score: {overall_result['overall_score']:.1f}/100")
    print(f"Performance Level: {overall_result['performance_level']}")
    print(f"Total Questions: {overall_result['total_questions']}")

if __name__ == "__main__":
    main()
