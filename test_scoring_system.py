#!/usr/bin/env python3
"""
Test script for the Enhanced Answer Scoring System
This demonstrates how the keyword-based scoring works
"""

from enhanced_scoring_system import EnhancedAnswerScorer

def test_scoring_system():
    """Test the enhanced scoring system with various answer examples"""
    
    print("=" * 80)
    print("ENHANCED ANSWER SCORING SYSTEM - TEST RESULTS")
    print("=" * 80)
    
    # Initialize the scorer
    scorer = EnhancedAnswerScorer("complete_answer_keys.json")
    
    # Test cases with different quality answers
    test_cases = [
        {
            "question_id": "1",
            "domain": "software_engineering",
            "answers": [
                {
                    "description": "Perfect Answer (All keywords present)",
                    "answer": "Compilation translates source code into machine code creating an executable file, while interpretation translates and executes code line by line without creating an executable file."
                },
                {
                    "description": "Good Answer (Most essential keywords present)",
                    "answer": "Compilation converts source code to machine code and creates an executable. Interpretation runs code line by line without making an executable."
                },
                {
                    "description": "Partial Answer (Some keywords missing)",
                    "answer": "Compilation makes executable files from source code. Interpretation runs code directly."
                },
                {
                    "description": "Poor Answer (Few keywords)",
                    "answer": "Compilation and interpretation are different ways to run code."
                },
                {
                    "description": "Wrong Answer (No relevant keywords)",
                    "answer": "HTML is a markup language used for creating web pages."
                }
            ]
        },
        {
            "question_id": "1",
            "domain": "data_science",
            "answers": [
                {
                    "description": "Perfect Answer",
                    "answer": "Data Science is a multidisciplinary field that uses data, statistics, algorithms, and machine learning to extract insights and discover patterns."
                },
                {
                    "description": "Good Answer",
                    "answer": "Data Science combines statistics, machine learning, and data analysis to find insights from data."
                },
                {
                    "description": "Partial Answer",
                    "answer": "Data Science is about analyzing data to find patterns."
                }
            ]
        }
    ]
    
    for test_case in test_cases:
        question_id = test_case["question_id"]
        domain = test_case["domain"]
        answers = test_case["answers"]
        
        print(f"\n🔍 TESTING: {domain.upper()} - Question {question_id}")
        print("-" * 60)
        
        for i, answer_data in enumerate(answers, 1):
            description = answer_data["description"]
            answer = answer_data["answer"]
            
            print(f"\n📝 Test {i}: {description}")
            print(f"Answer: {answer}")
            
            # Evaluate the answer
            result = scorer.evaluate_answer(question_id, answer, domain)
            
            print(f"Score: {result['score']}/100")
            print(f"Feedback: {result['feedback']}")
            
            # Show detailed analysis
            analysis = result['analysis']
            if analysis:
                print(f"Matched Keywords: {', '.join(analysis.get('matched_keywords', []))}")
                if analysis.get('essential_missing'):
                    print(f"Missing Essential: {', '.join(analysis['essential_missing'])}")
                print(f"Total Keywords Found: {analysis.get('matched_count', 0)}/{analysis.get('total_keywords', 0)}")
            
            print("-" * 40)
    
    # Test multiple answers evaluation
    print(f"\n📊 MULTIPLE ANSWERS EVALUATION")
    print("=" * 60)
    
    multiple_answers = [
        {"question_id": "1", "answer": "Compilation translates source code to machine code creating executables. Interpretation runs code line by line."},
        {"question_id": "2", "answer": "Polymorphism allows different objects to be treated as the same type through method overriding."},
        {"question_id": "3", "answer": "Encapsulation bundles data and methods in a class with private data and public methods."}
    ]
    
    overall_result = scorer.evaluate_multiple_answers(multiple_answers, "software_engineering")
    
    print(f"Overall Score: {overall_result['overall_score']:.1f}/100")
    print(f"Performance Level: {overall_result['performance_level']}")
    print(f"Total Questions: {overall_result['total_questions']}")
    
    print(f"\nIndividual Results:")
    for i, result in enumerate(overall_result['individual_results'], 1):
        print(f"  Q{i}: {result['score']}/100 - {result['feedback']}")

def interactive_test():
    """Interactive mode for testing custom answers"""
    print("\n" + "=" * 80)
    print("INTERACTIVE TESTING MODE")
    print("=" * 80)
    
    scorer = EnhancedAnswerScorer("complete_answer_keys.json")
    
    while True:
        print("\nAvailable Questions:")
        print("Software Engineering: 1-15")
        print("Data Science: 1-10")
        
        try:
            domain = input("\nEnter domain (software_engineering/data_science): ").strip()
            if domain not in ["software_engineering", "data_science"]:
                print("Invalid domain!")
                continue
                
            question_id = input("Enter question ID: ").strip()
            answer = input("Enter your answer: ").strip()
            
            if not answer:
                print("No answer provided!")
                continue
            
            result = scorer.evaluate_answer(question_id, answer, domain)
            
            print(f"\n📊 RESULTS:")
            print(f"Question: {result['question']}")
            print(f"Score: {result['score']}/100")
            print(f"Feedback: {result['feedback']}")
            
            analysis = result['analysis']
            if analysis:
                print(f"Matched Keywords: {', '.join(analysis.get('matched_keywords', []))}")
                if analysis.get('essential_missing'):
                    print(f"Missing Essential: {', '.join(analysis['essential_missing'])}")
            
            continue_test = input("\nTest another answer? (y/n): ").strip().lower()
            if continue_test != 'y':
                break
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    # Run the test cases
    test_scoring_system()
    
    # Ask if user wants to try interactive mode
    try:
        interactive = input("\nWould you like to try interactive mode? (y/n): ").strip().lower()
        if interactive == 'y':
            interactive_test()
    except KeyboardInterrupt:
        print("\nGoodbye!")
