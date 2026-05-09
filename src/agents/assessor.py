import json
import os
from dotenv import load_dotenv
from openai import OpenAI

def assess_user(user_input: dict) -> dict:
    load_dotenv()
    
    # 1. Initialize the OpenAI client using the key from .env
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    # 2. Send a chat completion request to gpt-4o-mini
    system_prompt = (
        "you are a senior coding mentor. "
        "Assess the user's current level and return ONLY a raw JSON "
        "object with no markdown and no explanation with these exact keys:\n"
        "- level: one of \"beginner\", \"intermediate\", \"advanced\"\n"
        "- strong_languages: list of languages they know well\n"
        "- weak_areas: list of specific gaps or weaknesses\n"
        "- recommended_stack: the stack they should focus on given their goal\n"
        "- assessment_summary: 2-3 sentences summarizing their profile"
    )
    
    user_message = (
        f"Languages: {user_input.get('languages')}\n"
        f"Experience: {user_input.get('experience_years')}\n"
        f"Projects: {user_input.get('projects_built')}\n"
        f"Goal: {user_input.get('goal')}\n"
        f"Hours per week: {user_input.get('hours_per_week')}\n"
        f"Timeline: {user_input.get('timeline_weeks')}"
    )
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )
    
    raw_content = response.choices[0].message.content.strip()
    
    # 3. Strip any markdown from the response
    clean_content = raw_content
    if clean_content.startswith("```"):
        clean_content = clean_content.strip("`").strip()
        if clean_content.lower().startswith("json"):
            clean_content = clean_content[4:].strip()
            
    # 4 & 5. Parse and return the JSON dict, wrap in try/except
    try:
        parsed_data = json.loads(clean_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from OpenAI response. Error: {e}. Raw content: {raw_content}")
        
    # 6. Print "Assessment complete for: [goal]" on success
    print(f"Assessment complete for: {user_input.get('goal')}")
    
    return parsed_data
