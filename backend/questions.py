import random

INTERVIEW_QUESTIONS = [
    "Tell me about yourself and your background.",
    "What are your greatest strengths?",
    "What is your biggest weakness?",
    "Why do you want to work for this company?",
    "Where do you see yourself in 5 years?",
    "Tell me about a time you faced a challenge at work and how you handled it.",
    "Describe a situation where you had to work with a difficult team member.",
    "What is your greatest professional achievement?",
    "Why are you leaving your current job?",
    "How do you handle stress and pressure?",
    "Tell me about a time you failed and what you learned from it.",
    "What makes you unique compared to other candidates?",
    "Describe your ideal work environment.",
    "How do you prioritize your work?",
    "What are your salary expectations?",
]

def get_random_questions(count=3):
    """Return a specified number of random interview questions."""
    return random.sample(INTERVIEW_QUESTIONS, min(count, len(INTERVIEW_QUESTIONS)))
