import json
import os
from dotenv import load_dotenv
from openai import OpenAI

def review_curriculum(curriculum: dict, assessment: dict) -> dict:
    load_dotenv()
    
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    system_prompt = (
        "You are a coding bootcamp curriculum reviewer. "
        "Review the provided curriculum against the user's assessment. "
        "Return ONLY a raw JSON object with no markdown and no explanation with these exact keys:\n"
        "- overall_feedback: string summarizing the review\n"
        "- difficulty_rating: string like 'too easy', 'just right', 'too hard'"
    )
    
    user_message = (
        f"Assessment:\n{json.dumps(assessment, indent=2)}\n\n"
        f"Curriculum:\n{json.dumps(curriculum, indent=2)}"
    )
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )
    
    raw_content = response.choices[0].message.content.strip()
    
    clean_content = raw_content
    if clean_content.startswith("```"):
        clean_content = clean_content.strip("`").strip()
        if clean_content.lower().startswith("json"):
            clean_content = clean_content[4:].strip()
            
    try:
        parsed_data = json.loads(clean_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from OpenAI response. Error: {e}. Raw content: {raw_content}")
        
    return parsed_data
