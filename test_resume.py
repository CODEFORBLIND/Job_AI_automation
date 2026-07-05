import os
import json
from dotenv import load_dotenv
from src.my_linkedin_automation.crew import generate_resume_from_template

# Load env variables
load_dotenv()

def test_pdf_generation():
    print("🚀 Starting PDF Generation Test...")
    
    # 1. Simulate the exact JSON output the AI *would* have produced
    simulated_ai_output = """
    {
      "job_title": "Senior Frontend Developer - React",
      "scan_to_shelf_bullet_1": "Architected a highly responsive React.js frontend for 50+ test users, optimizing component rendering to achieve a 95% Lighthouse performance score.",
      "scan_to_shelf_bullet_2": "Engineered real-time Vision AI integration, establishing seamless data pipelines that processed grocery receipts with 95% accuracy.",
      "linkedin_agent_bullet_1": "Developed a modular Python automation agent using CrewAI, integrating complex data workflows to eliminate 10 hours of manual processing per week.",
      "linkedin_agent_bullet_2": "Designed robust error-handling protocols for automated web scraping tasks, ensuring 99.9% uptime for continuous data extraction."
    }
    """
    
    # 2. Define a fake company name
    test_company = "Google_Test"
    
    # 3. Call the tool using .run() 👇
    print("Calling the tool...")
    result = generate_resume_from_template.run(
        company_name=test_company, 
        tailored_data_json=simulated_ai_output
    )
    
    print(f"\n✅ Test Complete!")
    print(f"Result Message: {result}")
    print("Check the 'tailored_resumes' folder for your PDF!")

if __name__ == "__main__":
    test_pdf_generation()