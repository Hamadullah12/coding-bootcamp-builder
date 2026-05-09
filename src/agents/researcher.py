import json
import os
from dotenv import load_dotenv
from openai import OpenAI

def research_projects(assessment: dict) -> list:
    load_dotenv()
    
    # 1. Initialize the OpenAI client using the key from .env
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    # 2. Send a chat completion request to gpt-4o-mini
    system_prompt = (
        "you are a coding curriculum researcher. "
        "Based on the assessment provided, find and return ONLY a raw JSON "
        "array with no markdown and no explanation.\n"
        "The array must contain exactly 8 project objects.\n"
        "Each project object must have these exact keys:\n"
        "- title: short project name\n"
        "- description: what the project does in one sentence\n"
        "- skills_taught: list of 3-4 specific skills this project teaches\n"
        "- difficulty: one of \"easy\", \"medium\", \"hard\"\n"
        "- estimated_hours: integer number of hours to complete\n"
        "- why_this_project: one sentence explaining why it fits this user"
    )
    
    user_message = (
        "Assessment Details:\n"
        f"{json.dumps(assessment, indent=2)}"
    )
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )
    
    raw_content = response.choices[0].message.content.strip()
    
    # 3. Strip markdown
    clean_content = raw_content
    if clean_content.startswith("```"):
        clean_content = clean_content.strip("`").strip()
        if clean_content.lower().startswith("json"):
            clean_content = clean_content[4:].strip()
            
    # 5. Wrap in try/except and raise a clear error if parsing fails
    try:
        parsed_data = json.loads(clean_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from OpenAI response. Error: {e}. Raw content: {raw_content}")
        
    # 4. Validate that exactly 8 projects are returned
    if not isinstance(parsed_data, list):
        raise ValueError(f"Expected a JSON array, but got {type(parsed_data).__name__}.")
        
    if len(parsed_data) != 8:
        raise ValueError(f"Expected exactly 8 projects, but got {len(parsed_data)}.")
        
    # 6. Print "Research complete. 8 projects found." on success
    print("Research complete. 8 projects found.")
    
    return parsed_data
