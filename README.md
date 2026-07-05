That color change is a classic Markdown formatting quirk!

Looking at your screenshot and the code you provided, the issue is that **you opened a code block but forgot to close it.**

Right under `## 📂 Project Structure`, you typed ````text` to start the code block for your folder tree. But because you didn't put a closing ````` at the end of the tree, VS Code thinks your *entire* Readme file from that point downward is just one giant block of code. That's why the colors changed!

You also have a few spots in the "Installation", "Usage", and "Error Handling" sections where you put terminal commands as plain text. On GitHub, those will look a bit messy.

Here is your fully corrected and perfectly formatted `README.md`. I added the missing backticks to close the tree, and I formatted your terminal commands so they will look beautiful on GitHub.

Copy this entire block and replace the contents of your file:

```markdown
# 🚀 Autonomous Career Agent (Agentic AI)

An enterprise-grade, multi-agent AI orchestrator built with **CrewAI** that automates the entire job search lifecycle. This system autonomously hunts for jobs, parses resumes against specific ATS requirements, dynamically curates technical study plans, schedules calendar events, and generates customized PDF application assets.

## 🌟 Key Features

*   **Autonomous Job Scouting:** Utilizes the Tavily API to deep-search the web for raw, untruncated job application links (bypassing gated platforms).
*   **Intelligent ATS Scoring:** Semantically compares a local PDF resume against live job descriptions to calculate an ATS compatibility score and identify critical skill gaps.
*   **Dynamic Upskilling Curriculum:** Automatically curates a "Weekend Study Plan" by fetching the highest-quality tutorials and documentation tailored to exact missing skills.
*   **Make.com & Google Calendar Integration:** Fires secure webhooks with precise ISO-8601 formatting (accounting for exact timezone offsets) to instantly schedule study blocks.
*   **Automated Email Dispatch:** Sends beautifully formatted markdown reports and study plans directly to your inbox via secure SMTP.
*   **Smart Database Tracking:** Logs all simulated applications to a local CSV database equipped with automated duplicate-detection logic.
*   **On-the-Fly PDF Generation:** Injects JSON data into Jinja2 HTML templates to programmatically render, style, and save custom-tailored `.pdf` cover letters and resumes.
*   **Resilient API Architecture:** Configured via OpenRouter to utilize Gemini models with built-in token capping, rate-limiting (`max_rpm`), and multi-tier retry loops to bypass server overloads.

---

## 🛠️ Tech Stack & Frameworks

*   **Core Orchestration:** [CrewAI](https://crewai.com/) (Sequential Process)
*   **Language Models:** Google Gemini 2.5 Flash (via [OpenRouter API](https://openrouter.ai/))
*   **Web Search:** [Tavily AI](https://tavily.com/)
*   **Automation Backend:** [Make.com](https://www.make.com/) & Google Calendar API
*   **PDF & Templating:** `PyPDF2`, `xhtml2pdf` (`pisa`), `Jinja2`, `markdown`
*   **Language:** Python 3.10+

---

## 🤖 The Agent Crew Architecture

This system utilizes a highly modular, 6-agent architecture where each agent has strict domain isolation and specific tool access:

1.  **Multi-Platform Technical Job Scout:** Deep-searches job boards for direct application links.
2.  **Expert Career Strategist & ATS Specialist:** Extracts text from local PDFs and performs semantic gap analysis.
3.  **Technical Upskill Mentor:** Curates learning resources for missing technical competencies.
4.  **Job Application Logistics Coordinator:** Handles external communications (Emails) and webhook triggers.
5.  **Cover Letter Writer:** Drafts highly personalized cover letters based on the ATS analysis.
6.  **Resume Tailor:** Restructures existing resume bullet points to maximize keyword matching for the target role.

---

## 📂 Project Structure

```text
my_linkedin_automation/
├── src/
│   └── my_linkedin_automation/
│       ├── config/
│       │   ├── agents.yaml      # Agent roles, goals, and backstories
│       │   └── tasks.yaml       # Task descriptions and expected outputs
│       ├── main.py              # Entry point for execution
│       ├── crew.py              # Crew, Agent, and Tool definitions
│       └── resume_template.html # Jinja2 HTML template for PDF generation
├── cover_letters/               # Auto-generated PDFs (Output)
├── tailored_resumes/            # Auto-generated PDFs (Output)
├── .env                         # API Keys and App Passwords
├── applied_jobs_tracker.csv     # Local database of processed jobs
├── RAW_TOOL_LINKS.txt           # Debugging log for web searches
└── resume.pdf                   # The base resume input

```

---

## ⚙️ Installation & Setup

**1. Clone the repository**

```bash
git clone [https://github.com/yourusername/autonomous-career-agent.git](https://github.com/yourusername/autonomous-career-agent.git)
cd autonomous-career-agent

```

**2. Set up a Virtual Environment**

```bash
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate

```

**3. Install Dependencies**

```bash
pip install crewai tavily-python PyPDF2 xhtml2pdf jinja2 markdown python-dotenv requests

```

**4. Environment Variables**
Create a `.env` file in the root directory and add the following keys:

```env
OPENROUTER_API_KEY=your_openrouter_key
TAVILY_API_KEY=your_tavily_key
MAKE_WEBHOOK_URL=your_make_webhook_url
GMAIL_APP_PASSWORD=your_16_digit_app_password

```

---

## 🚀 Usage

Execute the main pipeline by running the following command from the root directory:

```bash
# Windows PowerShell
$env:CREWAI_TELEMETRY_OPT_OUT="true"; $env:PYTHONPATH="src"; python src/my_linkedin_automation/main.py

```

Upon execution, the terminal will prompt you for your upcoming availability:

```text
📅 What date are you free to study the prep material? (YYYY-MM-DD): 
⏰ What time do you want to start? (HH:MM in 24-hr format, e.g., 14:00):

```

The agents will sequentially execute their tasks. Upon completion, the system outputs:

* A newly scheduled study event on your **Google Calendar**.
* An ATS gap report and Study Plan in your **Email Inbox**.
* A logged entry in `applied_jobs_tracker.csv`.
* Freshly minted PDFs in the output directories.

---

## 🛡️ Error Handling & System Resiliency

To prevent premature crashes during long agentic runs, this application implements robust safeguards:

* **Token Capping:** (`max_tokens=4000`) Prevents `402 Payment Required` errors on free-tier OpenRouter accounts by limiting speculative context windows.
* **Retry Logic:** (`max_retries=5`) Automatically catches and retries `503 Service Unavailable` exceptions caused by upstream LLM server overloads.
* **Rate Limiting:** (`max_rpm=3`) Throttles agent execution to respect strict API limits.

---

