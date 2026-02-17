import os
import httpx
from dotenv import load_dotenv

load_dotenv()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_API_KEY = os.getenv("AZURE_API_KEY")


async def critique_answer(question: str, answer: str) -> str:
    """Use Azure GPT-4O to critique an interview answer."""
    
    prompt = f"""You are an expert interview coach. Analyze the following interview question and answer.

Question: {question}

Answer: {answer}

Provide constructive feedback on:
1. Content quality and relevance
2. Structure and clarity
3. Specific strengths
4. Areas for improvement
5. Suggested improvements

Be specific, constructive, and actionable in your feedback."""

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY,
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are an expert interview coach providing constructive feedback on interview answers."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            AZURE_OPENAI_ENDPOINT,
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]


async def generate_final_summary(critiques: list) -> str:
    """Generate a comprehensive final summary of all critiques."""
    
    critiques_text = "\n\n".join([
        f"Question {i+1}: {c['question']}\nAnswer: {c['answer']}\nFeedback: {c['critique']}"
        for i, c in enumerate(critiques)
    ])
    
    prompt = f"""You are an expert interview coach. Based on the following interview questions, answers, and individual feedback, provide a comprehensive final summary.

{critiques_text}

Provide a final summary that includes:
1. Overall performance assessment
2. Key strengths demonstrated across all answers
3. Common patterns or issues to address
4. Top 3-5 specific recommendations for improvement
5. Encouragement and next steps

Be constructive, specific, and actionable."""

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY,
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are an expert interview coach providing comprehensive feedback summaries."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            AZURE_OPENAI_ENDPOINT,
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
