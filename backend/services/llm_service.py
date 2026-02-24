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


async def analyse_interview_conversation(messages: list) -> str:
    """Analyze an interview conversation and provide comprehensive feedback."""
    
    # Filter out system messages and format conversation
    conversation_text = ""
    for msg in messages:
        if msg.role == "system":
            continue
        role_label = "Interviewer" if msg.role == "assistant" else "Candidate"
        conversation_text += f"{role_label}: {msg.content}\n\n"
    
    # can you under this add subpoints to show what a 1/3, 2/3 and 3/3 answer looks like (with an example)and get it to rate the STAR framework use out of 3
    prompt = f"""You are an expert interview coach. Analyze the following interview conversation between an AI interviewer and a candidate.

Interview Transcript:
{conversation_text}

Provide a comprehensive analysis that includes:

1. **Overall Performance Assessment**
   - Rate the candidate's overall performance
   - Assess communication skills and professionalism

2. **Key Strengths**
   - Highlight specific strong responses or techniques
   - Note positive communication patterns

3. **Areas for Improvement**
   - Identify specific weaknesses or gaps
   - Point out missed opportunities

4. **Content Analysis**
   - Evaluate the depth and relevance of answers
   - Assess technical knowledge (if applicable)
   - Note use of examples and specifics

5. **Communication Style**
   - STAR Framework Usage
   - Confidence and engagement
   - Structure and organization of responses

6. **Actionable Recommendations**
   - Provide 3-5 specific, actionable steps for improvement
   - Suggest practice areas or topics to study

7. **Encouragement & Next Steps**
   - Provide motivational feedback
   - Suggest next steps for interview preparation

Be specific, constructive, and actionable in your feedback. Reference actual parts of the conversation where relevant."""

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY,
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are an expert interview coach providing detailed, constructive feedback on interview performances."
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
