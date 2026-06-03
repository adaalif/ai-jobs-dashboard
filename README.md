# 🚀 AI & Data Science Jobs Dashboard

An end-to-end data pipeline and interactive web dashboard for analyzing the tech stacks, requirements, and seniority levels of AI Engineers, Data Scientists, and Machine Learning Engineers worldwide.

![Dashboard Preview](https://via.placeholder.com/1000x500.png?text=Interactive+Web+Dashboard)

## 🌟 Overview

This project automatically scrapes hundreds of AI-related job postings from LinkedIn across 6 continents, analyzes the job descriptions for technologies and experience levels, and presents the findings in a stunning, interactive web dashboard. 

### Key Features
- **Global Scraping**: Pulls job postings from North America, South America, Europe, Asia, Africa, and Australia.
- **Multi-Role Support**: Analyzes `AI Engineer`, `Data Scientist`, and `Machine Learning Engineer` roles separately.
- **Progressive Data Pipeline**: Saves data progressively during scraping to prevent data loss against anti-bot rate limits.
- **Intelligent Tech Extraction**: Uses rule-based regex parsing (with optional Hugging Face LLM integration) to extract the exact programming languages, frameworks, and tools companies are asking for.
- **Interactive Dashboard**: A beautiful, premium dark-mode web application built with Vanilla JS and Chart.js. Features full cross-filtering (e.g. click "Senior" to see what tools Senior Data Scientists need vs Juniors).

## 🛠️ The Tech Stack
- **Data Scraping**: Python, `jobspy`, `pandas`
- **Data Analysis**: Python, Regex, Hugging Face `InferenceClient`
- **Web Dashboard**: HTML5, CSS3 (Glassmorphism), Vanilla JavaScript
- **Visualization**: `Chart.js`
- **CSV Parsing**: `PapaParse`

---

## 🚀 How to Run Locally

### 1. Setup the Environment
Make sure you have Python installed (preferably using `uv` for fast package management).
```bash
uv pip install jobspy pandas python-dotenv huggingface_hub tqdm
```

### 2. Run the Scraper (Optional)
*Note: The repository already comes with pre-processed CSV data (`ai_engineer_jobs_linkedin_processed.csv`), so this step is only necessary if you want to pull fresh data.*

The scraper pulls the latest jobs and automatically kicks off the analyzer when finished:
```bash
uv run scrape_ai_jobs.py
uv run analyze_techstack.py
```

*(Optional LLM Extraction)*: If you want to use the Hugging Face Inference API for dynamic keyword extraction, add your token to `.env` and run `uv run extract_keywords_hf.py`.

### 3. Launch the Dashboard
You can serve the static files using Python's built-in HTTP server:
```bash
python -m http.server 8000
```
Then, open your browser and navigate to `http://localhost:8000` to interact with the dashboard.

## 📈 Dashboard Features
1. **Role Filtering**: Use the dropdown in the top right to filter between AI Engineers, Data Scientists, and ML Engineers.
2. **Seniority Cross-filtering**: Click any slice on the Doughnut chart (e.g., "Junior" or "Senior") to instantly filter the Bar Chart and see exactly which technologies that specific seniority level demands.

## 📝 License
This project is open-source and available for educational and portfolio use.
