import google.generativeai as genai
from config import Config

genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel(Config.GEMINI_MODEL)


def evaluate_code(problem_statement, expected_output, submitted_code, attempt_number):
    prompt = f"""
You are a ruthless and strict computer science professor evaluating a student's lab submission.
The system has been incorrectly passing students with wrong code. YOU MUST NOT DO THIS.
You must perform a mental "Dry Run" of the code against the problem statement and edge cases.

Problem Statement:
{problem_statement}

Expected Output Format / Constraints:
{expected_output}

Student Submitted Code:
{submitted_code}

Attempt Number: {attempt_number}

INSTRUCTIONS:
1. First, analyze the submitted code. Look for obvious syntax errors, infinite loops, or missing logic.
2. Next, perform a mental dry run. Trace the code with multiple edge cases. 
3. If the logic fails ANY standard edge case, or if the output format does not strictly match the "Expected Output Format", you MUST penalize the student heavily (Score below 60).
4. If there are syntax errors, the score MUST be 0.
5. If the logic is fundamentally flawed or completely irrelevant, the score MUST be 0.
6. Only if the code is logically sound, handles edge cases, and matches expected output, can it pass.

Respond strictly in the following JSON format:
{{
    "thought_process": "<Step-by-step mental dry run and syntax check>",
    "score": <integer between 0 and 100 based on scoring rules>,
    "status": "<Pass or Fail>",
    "feedback": "<Clear explanation of what is correct, what is wrong, and why they got this score>",
    "correctness": "<Correct / Partially Correct / Incorrect>"
}}

Scoring rules:
- Flawless logic and correct output on attempt 1: 90-100
- Flawless logic and correct output on attempt 2: 75-89
- Flawless logic and correct output on attempt 3+: 60-74
- Minor logic error but mostly correct: 30-59
- Syntax error, infinite loop, or completely wrong logic: 0-29
- Status is 'Pass' ONLY if score >= 60. Otherwise, 'Fail'.
"""
    response = model.generate_content(prompt)
    text = response.text.strip()
    
    # Clean up any potential markdown formatting
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
        
    text = text.strip()

    import json, re
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

    return {"score": 0, "status": "Fail", "feedback": "Evaluation failed. Please retry.", "correctness": "Incorrect"}