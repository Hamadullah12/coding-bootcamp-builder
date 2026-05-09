import json
import os
from dotenv import load_dotenv
from openai import OpenAI

def build_curriculum(assessment: dict, projects: list, timeline_weeks: int) -> dict:
    load_dotenv()
    
    # 1. Initialize the OpenAI client using the key from .env
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    # 2. Send a chat completion request to gpt-4o-mini
    system_prompt = (
        "you are a coding bootcamp curriculum designer. "
        "Using the assessment and project list provided, build a "
        "structured week-by-week curriculum and return ONLY a raw JSON object "
        "with no markdown and no explanation with these exact keys:\n"
        "- total_weeks: integer\n"
        "- weekly_hours: integer\n"
        "- stack_focus: string\n"
        "- weeks: a list of week objects, each containing:\n"
        "  - week_number: integer\n"
        "  - theme: short title for the week\n"
        "  - project: the project title assigned to this week\n"
        "  - goals: list of 3 specific learning goals for this week\n"
        "  - deliverable: exactly what the user should have built by end of week\n"
        "  - resources: list of 2-3 specific resource names or types to use"
    )
    
    projects_text = "\n".join([f"- {p.get('title')}: {p.get('description')}" for p in projects])
    
    user_message = (
        f"Timeline (weeks): {timeline_weeks}\n"
        f"Assessment Summary: {assessment.get('assessment_summary')}\n\n"
        f"Projects:\n{projects_text}"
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
        
    # 4. Validate that weeks list length matches timeline_weeks
    weeks = parsed_data.get("weeks", [])
    if len(weeks) != timeline_weeks:
        raise ValueError(f"Expected exactly {timeline_weeks} weeks, but got {len(weeks)}.")
        
    # 6. Print "Curriculum built. [X] weeks planned." on success
    print(f"Curriculum built. {len(weeks)} weeks planned.")
    
    return parsed_data
