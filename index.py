import pandas as pd # type: ignore
import re

# 1. Load the raw dataset
input_path = 'Software_questions.csv'  # adjust path if needed
output_path = 'Software_questions_clean.csv'

df = pd.read_csv(input_path)

# 2. Drop rows with missing critical fields
#    Ensure each question and expected keywords exist
df = df.dropna(subset=['question', 'expected_keywords'])

# 3. Strip whitespace and unify column names
#    Standardize column names for consistency

df.columns = [col.strip().lower() for col in df.columns]

# 4. Clean the question text
#    - Strip leading/trailing whitespace
#    - Normalize spaces
#    - Lowercase

def clean_text(text):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text.lower()

df['question_clean'] = df['question'].apply(clean_text)

# 5. Parse expected keywords into lists
#    - Split on comma
#    - Strip spaces and lowercase each keyword

def parse_keywords(kw_str):
    parts = kw_str.split(',')
    return [part.strip().lower() for part in parts if part.strip()]

df['keywords_list'] = df['expected_keywords'].apply(parse_keywords)

# 6. (Optional) Filter out questions with too few keywords
#    e.g., at least 2 keywords for robust scoring

df = df[df['keywords_list'].apply(lambda lst: len(lst) >= 2)].reset_index(drop=True)

# 7. Save cleaned dataset
#    This CSV now contains:
#      question (original), question_clean, expected_keywords,
#      keywords_list, difficulty, topic

df.to_csv(output_path, index=False)

print(f"Preprocessing complete. Cleaned data saved to: {output_path}")
