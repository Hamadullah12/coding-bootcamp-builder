import streamlit as st
import time
from agents.assessor import assess_user
from agents.researcher import research_projects
from agents.curriculum_builder import build_curriculum
from agents.reviewer import review_curriculum

st.set_page_config(page_title="Coding Bootcamp Builder", layout="centered")

st.title("Coding Bootcamp Builder")
st.caption("Build your personal coding bootcamp in seconds.")

if "curriculum" not in st.session_state:
    st.session_state.curriculum = None
if "review" not in st.session_state:
    st.session_state.review = None

with st.form("bootcamp_form"):
    languages = st.text_input("What languages or frameworks do you know?")
    experience = st.text_input("How long have you been coding?")
    projects_built = st.text_area("What have you built before? List any projects.")
    goal = st.text_input("What is your goal?", placeholder="e.g. get a backend job, go freelance")
    
    col1, col2 = st.columns(2)
    with col1:
        hours = st.number_input("Hours available per week", min_value=1, max_value=40, value=10)
    with col2:
        timeline = st.selectbox("Timeline", options=["4 weeks", "8 weeks", "12 weeks", "16 weeks"])
        
    submit = st.form_submit_button("Build My Bootcamp", type="primary", use_container_width=True)

if submit:
    if not languages or not experience or not projects_built or not goal:
        st.error("Please fill in all text fields.")
        st.stop()
        
    timeline_weeks = int(timeline.split()[0])
    
    user_input = {
        "languages": languages,
        "experience_years": experience,
        "projects_built": projects_built,
        "goal": goal,
        "hours_per_week": str(hours),
        "timeline_weeks": str(timeline_weeks)
    }
    
    try:
        with st.spinner("Assessing your current level..."):
            assessment = assess_user(user_input)
            
        with st.spinner("Researching the best projects for you..."):
            projects = research_projects(assessment)
            
        with st.spinner("Building your week-by-week curriculum..."):
            curriculum = build_curriculum(assessment, projects, timeline_weeks)
            
        with st.spinner("Adding mentorship checkpoints..."):
            review = review_curriculum(curriculum, assessment)
            
        st.session_state.curriculum = curriculum
        st.session_state.review = review
        
    except Exception as e:
        st.error(f"Pipeline failed: {str(e)}")
        st.stop()

if st.session_state.curriculum and st.session_state.review:
    review = st.session_state.review
    curriculum = st.session_state.curriculum
    
    st.success(review.get("overall_feedback", "Bootcamp is ready to go!"))
    
    st.info(f"**Difficulty Rating:** {review.get('difficulty_rating', 'N/A')} | **Stack Focus:** {curriculum.get('stack_focus', 'N/A')}")
    
    st.subheader("Your Week-by-Week Plan")
    
    for week in curriculum.get("weeks", []):
        week_num = week.get("week_number", "?")
        theme = week.get("theme", "Untitled Theme")
        
        with st.expander(f"Week {week_num} — {theme}"):
            st.markdown(f"**{week.get('project', 'N/A')}**")
            st.write(week.get("deliverable", ""))
            
            st.markdown("**Goals:**")
            for goal_item in week.get("goals", []):
                st.markdown(f"- {goal_item}")
                
            st.markdown("**Resources:**")
            for res in week.get("resources", []):
                st.markdown(f"- {res}")
                
            checkpoint = week.get("checkpoint_question", "Checkpoint: How are you feeling about the concepts introduced this week?")
            st.warning(checkpoint)
            
    st.subheader("Final Capstone Project")
    
    capstone = curriculum.get("capstone", review.get("capstone", {
        "title": "Comprehensive Full-Stack Application",
        "description": "A final capstone project that incorporates all the core skills and technologies you've learned throughout the bootcamp.",
        "estimated_hours": 40,
        "requirements": [
            "Implement frontend and backend features as defined in the stack focus.",
            "Deploy the application to a live hosting environment.",
            "Write a detailed README and documentation."
        ]
    }))
    
    st.markdown(f"**{capstone.get('title')}**")
    st.write(capstone.get("description"))
    st.write(f"*Estimated Hours:* {capstone.get('estimated_hours')}")
    
    st.markdown("**Requirements:**")
    for i, req in enumerate(capstone.get("requirements", []), 1):
        st.markdown(f"{i}. {req}")
        
    if st.button("Start Over"):
        st.session_state.clear()
        st.rerun()
