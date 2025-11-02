#!/usr/bin/env python3
"""
Demo of the Enhanced Answer Scoring System
This shows how the keyword-based scoring works with examples
"""

import json
import re
from typing import Dict, List, Tuple, Any

class DemoScorer:
    def __init__(self):
        """Initialize with sample answer keys"""
        self.answer_keys = {
            "1": {
                "question": "What is HTML?",
                "answer_keywords": [
                    "html", "hypertext", "markup", "language", "web", "pages",
                    "structure", "content", "tags", "elements", "browser",
                    "display", "formatting", "semantic", "document"
                ],
                "essential_keywords": ["html", "markup", "language", "web"],
                "category": "Web Development",
                "difficulty": "Easy"
            },
            "2": {
                "question": "What is the difference between compilation and interpretation?",
                "answer_keywords": [
                    "compilation", "machine code", "executable", "translation", "source code",
                    "interpretation", "line by line", "execution", "runtime", "interpreter",
                    "compiler", "translates", "creates", "file", "processes"
                ],
                "essential_keywords": ["compilation", "interpretation", "machine code", "executable"],
                "category": "General Programming",
                "difficulty": "Medium"
            }
        }
        
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
    
    def extract_keywords(self, text: str) -> set:
        """Extract meaningful keywords from text"""
        if not text:
            return set()
        
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = {
            word for word in words 
            if word not in self.stop_words and len(word) > 2
        }
        return keywords
    
    def calculate_keyword_score(self, user_answer: str, answer_key: Dict[str, Any]) -> Tuple[int, str, Dict[str, Any]]:
        """Calculate score based on keyword matching"""
        if not user_answer or not user_answer.strip():
            return 0, "No answer provided", {"matched_keywords": [], "essential_missing": [], "total_keywords": 0}
        
        user_keywords = self.extract_keywords(user_answer)
        all_keywords = set(answer_key.get("answer_keywords", []))
        essential_keywords = set(answer_key.get("essential_keywords", []))
        
        matched_keywords = user_keywords.intersection(all_keywords)
        matched_essential = user_keywords.intersection(essential_keywords)
        
        total_keywords = len(all_keywords)
        essential_count = len(essential_keywords)
        matched_count = len(matched_keywords)
        matched_essential_count = len(matched_essential)
        
        # Scoring logic
        if matched_count == 0:
            score = 0
            feedback = "No relevant keywords found in your answer"
        elif matched_essential_count == essential_count:
            if matched_count == total_keywords:
                score = 100
                feedback = "Excellent! All keywords present, including essential ones"
            else:
                score = min(90, 70 + (matched_count - essential_count) * 2)
                feedback = f"Great! All essential keywords present plus {matched_count - essential_count} additional keywords"
        elif matched_essential_count > 0:
            essential_score = (matched_essential_count / essential_count) * 60
            additional_score = min(30, (matched_count - matched_essential_count) * 3)
            score = int(essential_score + additional_score)
            feedback = f"Good! {matched_essential_count}/{essential_count} essential keywords present, plus {matched_count - matched_essential_count} additional keywords"
        else:
            score = min(40, matched_count * 5)
            feedback = f"Partial credit: {matched_count} keywords found but missing essential concepts"
        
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
    
    def evaluate_answer(self, question_id: str, user_answer: str) -> Dict[str, Any]:
        """Evaluate a single answer"""
        if question_id not in self.answer_keys:
            return {
                "score": 0,
                "feedback": f"Question ID '{question_id}' not found",
                "analysis": {},
                "question": "Unknown question"
            }
        
        answer_key = self.answer_keys[question_id]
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

def main():
    """Demo the scoring system"""
    print("=" * 80)
    print("ENHANCED ANSWER SCORING SYSTEM - DEMO")
    print("=" * 80)
    
    scorer = DemoScorer()
    
    # Test cases for HTML question
    print("\n🔍 TESTING: What is HTML?")
    print("-" * 60)
    
    test_answers = [
        {
            "description": "Perfect Answer (All essential keywords + many others)",
            "answer": "HTML is a HyperText Markup Language used to create web pages. It uses tags and elements to structure content that browsers can display and format."
        },
        {
            "description": "Good Answer (All essential keywords present)",
            "answer": "HTML is a markup language for creating web pages with tags and elements."
        },
        {
            "description": "Partial Answer (Some essential keywords missing)",
            "answer": "HTML is a language used to create pages with tags."
        },
        {
            "description": "Poor Answer (Few keywords)",
            "answer": "HTML is used for web development."
        },
        {
            "description": "Wrong Answer (No relevant keywords)",
            "answer": "Python is a programming language used for data science."
        }
    ]
    
    for i, answer_data in enumerate(test_answers, 1):
        description = answer_data["description"]
        answer = answer_data["answer"]
        
        print(f"\n📝 Test {i}: {description}")
        print(f"Answer: {answer}")
        
        result = scorer.evaluate_answer("1", answer)
        
        print(f"Score: {result['score']}/100")
        print(f"Feedback: {result['feedback']}")
        
        analysis = result['analysis']
        if analysis:
            print(f"Matched Keywords: {', '.join(analysis.get('matched_keywords', []))}")
            if analysis.get('essential_missing'):
                print(f"Missing Essential: {', '.join(analysis['essential_missing'])}")
            print(f"Keywords Found: {analysis.get('matched_count', 0)}/{analysis.get('total_keywords', 0)}")
        
        print("-" * 40)
    
    # Test compilation vs interpretation question
    print(f"\n🔍 TESTING: Compilation vs Interpretation")
    print("-" * 60)
    
    compilation_answers = [
        {
            "description": "Excellent Answer",
            "answer": "Compilation translates source code into machine code creating an executable file, while interpretation translates and executes code line by line without creating an executable."
        },
        {
            "description": "Good Answer",
            "answer": "Compilation converts source code to machine code and creates executables. Interpretation runs code line by line."
        },
        {
            "description": "Partial Answer",
            "answer": "Compilation makes executable files. Interpretation runs code directly."
        }
    ]
    
    for i, answer_data in enumerate(compilation_answers, 1):
        description = answer_data["description"]
        answer = answer_data["answer"]
        
        print(f"\n📝 Test {i}: {description}")
        print(f"Answer: {answer}")
        
        result = scorer.evaluate_answer("2", answer)
        
        print(f"Score: {result['score']}/100")
        print(f"Feedback: {result['feedback']}")
        
        analysis = result['analysis']
        if analysis:
            print(f"Matched Keywords: {', '.join(analysis.get('matched_keywords', []))}")
            if analysis.get('essential_missing'):
                print(f"Missing Essential: {', '.join(analysis['essential_missing'])}")
        
        print("-" * 40)
    
    print(f"\n📊 SCORING SYSTEM SUMMARY")
    print("=" * 60)
    print("✅ 100 points: All essential keywords + all other keywords")
    print("✅ 90+ points: All essential keywords + some additional keywords")
    print("✅ 60-89 points: Some essential keywords + additional keywords")
    print("✅ 40-59 points: Some keywords but missing essential concepts")
    print("❌ 0-39 points: Few or no relevant keywords")
    print("\n🎯 Essential keywords must be present for high scores!")
    print("🔍 System extracts meaningful words and ignores common stop words")

if __name__ == "__main__":
    main()
