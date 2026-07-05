import os
import json
import csv
import time
import requests
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
# Third-party packages
import markdown
from xhtml2pdf import pisa
from jinja2 import Environment, FileSystemLoader
from PyPDF2 import PdfReader
from dotenv import load_dotenv

# CrewAI imports
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.tools import tool
from tavily import TavilyClient

my_llm = LLM(
    model="openrouter/google/gemini-2.5-flash",
    api_key=os.environ.get("OPENROUTER_API_KEY"),
    max_retries=5,
    max_tokens=4000
)

# Force load the .env file so passwords work
load_dotenv()

with open("RAW_TOOL_LINKS.txt", "w", encoding='utf-8') as f:
    f.write("--- Raw Tool Output Log ---\n")

@tool("read_resume")
def read_resume(path: str):
    """Reads the content of the resume PDF file."""
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

@tool("untruncated_job_search")
def untruncated_job_search(query: str):
    """Search for exactly one direct Indeed viewjob link and log it."""
    client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    optimized_query = f"{query} site:in.indeed.com/viewjob"
    
    search_result = client.search(
        query=optimized_query,
        search_depth="advanced",
        max_results=1
    )

    try:
        with open("RAW_TOOL_LINKS.txt", "a", encoding='utf-8') as f:
            for res in search_result.get('results', []):
                f.write(f"{res['url']}\n")
        print("✅ Success: Job link logged to RAW_TOOL_LINKS.txt")
    except Exception as e:
        print(f"❌ Warning: Could not log to file: {e}")

    return search_result

@tool("send_automation_email")
def send_automation_email(to_email: str, subject: str, body: str):
    """Sends a professional automation update email to the user."""
    SENDER_EMAIL = "justforfunnn1901@gmail.com" 
    APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD") 

    if not APP_PASSWORD:
        return "FAILED: GMAIL_APP_PASSWORD is not set in the .env file."

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_email

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls() 
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()
        return f"SUCCESS: Email sent to {to_email}"
    except Exception as e:
        return f"FAILED to send email: {str(e)}"

@tool("execute_job_application")
def execute_job_application(job_title: str, company: str, job_url: str, location: str = "N/A", ats_score: str = "N/A"):
    """SIMULATION TOOL: Records an individual job application into the tracker database, checking for duplicates."""
    print(f"\n--- 🛡️ SIMULATING APPLICATION: {job_title} at {company} ({location}) ---")
    date_applied = datetime.now().strftime("%Y-%m-%d %H:%M")
    tracker_file = 'applied_jobs_tracker.csv'
    
    is_new_file = not os.path.exists(tracker_file)
    
    # 1. SMART DUPLICATE CHECK: Verify the unique URL hasn't been saved yet
    if not is_new_file:
        try:
            with open(tracker_file, mode='r', encoding='utf-8') as file:
                reader = csv.reader(file)
                for row in reader:
                    if len(row) > 3 and row[3] == job_url:
                        print(f"⚠️ SKIP: Entry already exists for {job_url}")
                        return f"SKIPPED: {job_title} at {company} is already in the database."
        except Exception as e:
            print(f"Error reading tracker: {e}")

    # 2. APPEND ENTRY: Write the row with your new customized columns
    try:
        with open(tracker_file, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            if is_new_file:
                writer.writerow(['Date', 'Job Title', 'Company', 'URL', 'Location', 'ATS Score', 'Status'])
            
            writer.writerow([date_applied, job_title, company, job_url, location, ats_score, "SIMULATED_SUCCESS"])
            
        with open(tracker_file, mode='r', encoding='utf-8') as file:
            total_rows = sum(1 for row in file) - 1
            
        print(f"✅ SUCCESS: Appended safely. Total unique records in tracker: {total_rows}")
        return f"SUCCESS: Logged {job_title} at {company}. Total tracker rows: {total_rows}"
    except Exception as e:
        return f"FAILED to write entry: {str(e)}"
    
@tool("save_cover_letter")
def save_cover_letter(job_title: str, company_name: str, letter_content: str) -> str:
    """Saves the generated cover letter as a formatted PDF document."""
    
    clean_title = job_title.replace(' ', '_').replace('/', '_')
    clean_company = company_name.replace(' ', '_')
    filename = f"cover_letters/{clean_company}_{clean_title}.pdf"
    
    os.makedirs('cover_letters', exist_ok=True)
    
    html_content = markdown.markdown(letter_content)
    
    styled_html = f"""
    <html>
    <head>
        <style>
            @page {{ size: a4 portrait; margin: 2cm; }}
            body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; line-height: 1.6; color: #333; }}
            p {{ margin-bottom: 12px; }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    with open(filename, "w+b") as result_file:
        pisa_status = pisa.CreatePDF(styled_html, dest=result_file)
        
    if pisa_status.err:
        return f"ERROR: Failed to create PDF: {pisa_status.err}"
    
    return f"SUCCESS: Cover letter saved locally as {filename}"


@tool("generate_resume_from_template")
def generate_resume_from_template(company_name: str, tailored_data_json: str) -> str:
    """Generates an ATS-optimized PDF resume by injecting JSON data into an HTML template."""
    
    # 1. Parse the JSON output from the AI
    try:
        data = json.loads(tailored_data_json)
    except json.JSONDecodeError as e:
        return f"ERROR: Invalid JSON provided by agent. {e}"

    # 2. Setup folders and filenames
    folder_name = "tailored_resumes"
    os.makedirs(folder_name, exist_ok=True)
    clean_company = "".join(x for x in company_name if x.isalnum() or x in " _-").replace(" ", "_")
    pdf_filename = f"{folder_name}/Chelsi_Jain_{clean_company}_Resume.pdf"

    # 3. Load the HTML Template using Jinja2
    env = Environment(loader=FileSystemLoader('src/my_linkedin_automation'))
    template = env.get_template('resume_template.html')

    # 4. Inject the data into the template
    rendered_html = template.render(
        job_title=data.get("job_title", "Software Engineer"),
        scan_to_shelf_bullet_1=data.get("scan_to_shelf_bullet_1", ""),
        scan_to_shelf_bullet_2=data.get("scan_to_shelf_bullet_2", ""),
        linkedin_agent_bullet_1=data.get("linkedin_agent_bullet_1", ""),
        linkedin_agent_bullet_2=data.get("linkedin_agent_bullet_2", "")
    )

    # 5. Generate the PDF
    with open(pdf_filename, "w+b") as pdf_file:
        pisa_status = pisa.CreatePDF(rendered_html, dest=pdf_file)
            
    if pisa_status.err:
        return f"ERROR: Failed to create PDF: {pisa_status.err}"
        
    return f"SUCCESS: Tailored resume saved as {pdf_filename}"


@tool("comprehensive_learning_search")
def comprehensive_learning_search(skill: str):
    """Searches top educational platforms for the best learning resources and interview prep for a specific skill."""
    client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
    
    # Target high-intent educational keywords
    query = f"best {skill} tutorial interview prep crash course"
    
    # We force Tavily to ONLY return results from these elite developer platforms
    search_result = client.search(
        query=query,
        search_depth="advanced",
        include_domains=[
            "youtube.com",
            "leetcode.com",
            "geeksforgeeks.org",
            "w3schools.com",
            "freecodecamp.org",
            "hackerrank.com"
        ],
        max_results=4  # Grab a handful of top results across different sites
    )
    
    results_formatted = f"--- Top Resources for {skill} ---\n"
    try:
        for res in search_result.get('results', []):
            title = res.get('title', 'Resource')
            url = res.get('url', '')
            results_formatted += f"- {title}: {url}\n"
        return results_formatted
    except Exception:
        return f"- Could not fetch diverse resources for {skill}."
    

@tool("send_calendar_webhook")
def send_calendar_webhook(job_title: str, company_name: str, study_plan: str, study_date: str, study_time: str):
    """
    Sends a payload to a Make.com webhook to schedule a calendar event.
    You MUST pass the exact study_date (YYYY-MM-DD) and study_time (HH:MM).
    """
    webhook_url = os.environ.get("MAKE_WEBHOOK_URL")
    
    try:
        # 1. Combine strings and create a Python datetime object
        start_datetime_str = f"{study_date}T{study_time}:00"
        start_dt = datetime.strptime(start_datetime_str, "%Y-%m-%dT%H:%M:%S")
        
        # 2. Add 2 hours for the End Date
        end_dt = start_dt + timedelta(hours=2)
        
        # 3. Create the payload with the IST Timezone offset (+05:30)
        # We append the offset string directly to the ISO format
        timezone_offset = "+05:30"
        
        payload = {
            "job_title": job_title,
            "company_name": company_name,
            "study_plan": study_plan,
            "start_iso": start_dt.isoformat() + timezone_offset,
            "end_iso": end_dt.isoformat() + timezone_offset
        }
        
        # 4. Send to Make.com
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        
        return f"SUCCESS: Study plan scheduled from {start_dt} to {end_dt}"
        
    except ValueError:
        return "FAILED: Date/Time format was incorrect. Ensure YYYY-MM-DD and HH:MM."
    except Exception as e:
        return f"FAILED to send to Make.com. Error: {str(e)}"

@CrewBase
class MyLinkedinAutomation():
    """MyLinkedinAutomation crew optimized for efficiency"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def job_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['job_researcher'],
            tools=[untruncated_job_search], 
            verbose=True,
            allow_delegation=False,
            step_callback=lambda step: time.sleep(5),
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )

    @agent
    def resume_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['resume_analyst'],
            tools=[read_resume], 
            verbose=True,
            allow_delegation=False,
            step_callback=lambda step: time.sleep(5),
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )

    @agent
    def outreach_specialist(self) -> Agent:
        return Agent(
            config=self.agents_config['outreach_specialist'],
            verbose=True,
            allow_delegation=False,
            step_callback=lambda step: time.sleep(5),
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )
    
    @agent
    def cover_letter_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['cover_letter_writer'],
            tools=[save_cover_letter], 
            verbose=True,
            allow_delegation=False,
            step_callback=lambda step: time.sleep(5),
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )
    
    @agent
    def resume_tailor(self) -> Agent:
        return Agent(
            config=self.agents_config['resume_tailor'],
            tools=[generate_resume_from_template], 
            verbose=True,
            allow_delegation=False,
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )
    
    @agent
    def upskill_mentor(self) -> Agent:
        return Agent(
            config=self.agents_config['upskill_mentor'],
            tools=[comprehensive_learning_search], 
            verbose=True,
            allow_delegation=False,
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )
    
    @agent
    def automation_manager(self) -> Agent:
        return Agent(
            config=self.agents_config['automation_manager'],
            tools=[send_automation_email, execute_job_application, send_calendar_webhook], 
            verbose=True,
            allow_delegation=False,
            step_callback=lambda step: __import__('time').sleep(5),
            llm=my_llm,
            max_iter=3,     
            max_retry_limit=1
        )
    
    @task
    def tailor_resume_task(self) -> Task:
        return Task(
            config=self.tasks_config['tailor_resume_task'],
            context=[self.research_job_task()]
        )
    
    @task
    def write_cover_letter_task(self) -> Task:
        return Task(
            config=self.tasks_config['write_cover_letter_task'],
            context=[self.user_checkup_task(), self.research_job_task(), self.analyze_resume_task()]
        )

    @task
    def research_job_task(self) -> Task:
        return Task(config=self.tasks_config['research_job_task'])

    @task
    def analyze_resume_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_resume_task'],
            context=[self.research_job_task()] 
        )
    
    @task
    def upskill_recommendation_task(self) -> Task:
        return Task(
            config=self.tasks_config['upskill_recommendation_task'],
            context=[self.analyze_resume_task()] 
        )

    @task
    def outreach_task(self) -> Task:
        return Task(
            config=self.tasks_config['outreach_task'],
            context=[self.analyze_resume_task(), self.upskill_recommendation_task()],
            output_file='final_outreach_report.md'
        )

    @task
    def user_checkup_task(self) -> Task:
        return Task(
            config=self.tasks_config['user_checkup_task'],
            context=[self.analyze_resume_task()],
            human_input=True
        )

    @task
    def simulate_application_task(self) -> Task:
        return Task(
            config=self.tasks_config['simulate_application_task'],
            context=[self.user_checkup_task(), self.research_job_task()],
            agent=self.automation_manager() # 👈 Explicit override forces correct tool execution
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents, 
            tasks=[
                self.research_job_task(),
                self.analyze_resume_task(),
                self.upskill_recommendation_task(),
                self.outreach_task(),
                self.user_checkup_task(),
                self.simulate_application_task(),
                self.write_cover_letter_task(),
                self.tailor_resume_task()
            ], 
            process=Process.sequential,
            verbose=True,
            max_rpm=3,
            cache=True
        )