# HireVista - Software Engineering Quiz Platform

A modern web-based quiz application for assessing software engineering knowledge with intelligent answer verification and rating system.

## Features

- **Interactive Web Interface**: Modern, responsive design with smooth animations
- **Random Question Selection**: 10 questions randomly selected from the dataset
- **Timer System**: 60-second countdown for each question
- **Intelligent Answer Verification**: Uses text similarity algorithms to rate answers
- **Comprehensive Results**: Detailed feedback and performance analysis
- **Mobile Responsive**: Works perfectly on desktop and mobile devices

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project files**
   Make sure you have the following files in your project directory:
   - `app.py` (Flask web application)
   - `main.py` (Original command-line version)
   - `Software_questions.csv` (Question dataset)
   - `templates/index.html` (Web interface)
   - `requirements.txt` (Python dependencies)

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the web application**
   ```bash
   python app.py
   ```

4. **Access the application**
   Open your web browser and go to: `http://localhost:5000`

## Usage

### Web Interface (Recommended)
1. Open the application in your browser
2. Click "Start Quiz" to begin
3. Answer each question within the 60-second time limit
4. Navigate between questions using Previous/Next buttons
5. Submit your quiz to see detailed results
6. Review your performance and individual question feedback

### Command Line Interface
If you prefer the original command-line version:
```bash
python main.py
```

## File Structure

```
HireVista - final year project/
├── app.py                 # Flask web application
├── main.py                # Original command-line version
├── Software_questions.csv # Question dataset
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/
    └── index.html        # Web interface template
```

## Technical Details

### Answer Rating System
The application uses a sophisticated rating system based on text similarity:

- **5/5**: Excellent (80%+ similarity)
- **4/5**: Good (60-79% similarity)
- **3/5**: Fair (40-59% similarity)
- **2/5**: Poor (20-39% similarity)
- **1/5**: Very Poor (<20% similarity)
- **0/5**: No answer provided

### Performance Levels
- **Outstanding**: 90%+
- **Excellent**: 80-89%
- **Good**: 70-79%
- **Satisfactory**: 60-69%
- **Needs Improvement**: 50-59%
- **Poor**: <50%

## Dataset Format

The `Software_questions.csv` file should contain the following columns:
1. Question Number
2. Question
3. Answer
4. Category
5. Difficulty

## Customization

### Changing the Number of Questions
Edit the `app.py` file and modify the line:
```python
indices = random.sample(range(len(questions)), 10)  # Change 10 to desired number
```

### Modifying Timer Duration
In `templates/index.html`, change the timer value:
```javascript
let timeLeft = 60;  // Change 60 to desired seconds
```

### Adjusting Rating Thresholds
Modify the `rate_answer` function in `app.py` to change similarity thresholds.

## Troubleshooting

### Common Issues

1. **"No questions found in the dataset"**
   - Ensure `Software_questions.csv` is in the same directory as `app.py`
   - Check that the CSV file has the correct format

2. **Port already in use**
   - Change the port in `app.py`: `app.run(debug=True, host='0.0.0.0', port=5001)`

3. **Module not found errors**
   - Run `pip install -r requirements.txt` to install dependencies

### Support
For technical support or questions, please check the code comments or refer to the Flask documentation.

## License
This project is created for educational purposes as a final year project.
