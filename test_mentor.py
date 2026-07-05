import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew
# Import the new tool you just added to crew.py
from src.my_linkedin_automation.crew import comprehensive_learning_search

# Load your API keys (Gemini and Tavily)
load_dotenv()

def test_upskill_mentor():
    print("🚀 Starting Upskill Mentor Test...\n")
    
    # 1. Define the isolated Agent
    mentor_agent = Agent(
        role="Technical Upskilling Mentor",
        goal="Identify missing skills from ATS reports and curate the best free learning resources.",
        backstory="You are an empathetic, highly technical career coach. When a candidate lacks specific skills, you hunt down the highest-quality, free crash courses (YouTube, LeetCode, W3Schools) to help them bridge that gap.",
        tools=[comprehensive_learning_search],
        verbose=True,
        allow_delegation=False
    )
    
    # 2. Simulate the output from the Resume Analyst
    simulated_missing_skills = """
    Missing Skills Analysis: 
    The candidate has a strong frontend React background but the target job requires strict knowledge of Docker for containerization and AWS (Amazon Web Services) for deployment. The candidate has no cloud or DevOps experience listed.
    """
    
    # 3. Define the isolated Task
    mentor_task = Task(
        description=f"""
        1. Read this missing skills report: '{simulated_missing_skills}'.
        2. Identify the top missing skills (Docker, AWS).
        3. Use the 'comprehensive_learning_search' tool to find high-quality resources for those skills.
        4. Curate a "Weekend Study Plan" providing a mix of formats (e.g., Video tutorial, Reading/Doc, Practice Link).
        5. Format the output cleanly using Markdown.
        """,
        expected_output="A highly curated 'Weekend Study Plan' containing a mix of reading, watching, and practice links.",
        agent=mentor_agent
    )
    
    # 4. Create a Mini-Crew with JUST this one agent
    mini_crew = Crew(
        agents=[mentor_agent],
        tasks=[mentor_task],
        verbose=True
    )
    
    # 5. Run the isolated test!
    result = mini_crew.kickoff()
    
    print("\n✅ Test Complete! Here is the Mentor's Output:\n")
    print(result)

if __name__ == "__main__":
    test_upskill_mentor()