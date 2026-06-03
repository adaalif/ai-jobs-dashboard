import pandas as pd
import re
from collections import Counter

# Define a list of common technologies we want to look for in AI Engineer roles
TECH_KEYWORDS = [
    # Languages
    "python", "c++", "java", "rust", "go", "javascript", "typescript", "sql", "r",
    
    # ML/DL Frameworks
    "pytorch", "tensorflow", "keras", "scikit-learn", "sklearn", "jax",
    
    # GenAI / LLM specific
    "llm", "langchain", "llamaindex", "openai", "hugging face", "huggingface", 
    "transformers", "rag", "vector db", "pinecone", "milvus", "weaviate", "qdrant",
    
    # Cloud & DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ci/cd",
    
    # Data tools
    "spark", "hadoop", "kafka", "snowflake", "databricks", "pandas", "numpy"
]

def extract_tech_stack(csv_file):
    print(f"Loading data from {csv_file}...\n")
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: {csv_file} not found. Make sure the scraper has finished running.")
        return
    
    # Drop rows without a description
    df = df.dropna(subset=['description'])
    total_jobs = len(df)
    
    print(f"Analyzing {total_jobs} job descriptions for tech stack keywords...\n")
    
    # We will count how many jobs mention each technology and their seniority levels
    tech_counts = Counter()
    level_counts = Counter()
    levels = []
    technologies = []
    
    # Iterate through each job description
    for title, text in zip(df['title'], df['description']):
        if not isinstance(text, str):
            levels.append("Mid-Level / Unspecified")
            technologies.append("")
            continue
            
        if not isinstance(title, str):
            title = ""
            
        # --- SENIORITY ANALYSIS ---
        title_lower = title.lower()
        text_lower = text.lower()
        combined_text = title_lower + " " + text_lower
        
        level = None
        
        if any(w in title_lower for w in ["senior", "sr", "sr.", "lead", "principal", "staff", "head", "manager", "director"]):
            level = "Senior / Lead"
        elif any(w in title_lower for w in ["junior", "jr", "jr.", "associate"]):
            level = "Junior"
        elif any(w in title_lower for w in ["intern", "new grad", "fresh grad", "entry level", "graduate"]):
            level = "Fresh Grad / Entry Level"
            
        # If title doesn't specify, try to extract years of experience
        if not level:
            # Matches "3+ years of experience", "2-4 years of relevant industry experience", etc.
            exp_match = re.search(r'(\d+)\s*(?:\+|-|to|and)?\s*(?:\d+)?\s*years?(?:\s*of)?(?:\s+[a-z]+){0,4}\s*experience', text_lower)
            if exp_match:
                try:
                    years = int(exp_match.group(1))
                    if years >= 5:
                        level = "Senior / Lead"
                    elif years >= 2:
                        level = "Mid-Level (2-4 YOE)"
                    else:
                        level = "Fresh Grad / Entry Level"
                except ValueError:
                    pass
                    
        # Fallbacks if still no level found
        if not level:
            if any(w in text_lower for w in ["new grad", "fresh grad", "entry level"]):
                level = "Fresh Grad / Entry Level"
            else:
                level = "Mid-Level / Unspecified"
                
        levels.append(level)
        level_counts[level] += 1
            
        # --- TECH STACK ANALYSIS ---
        job_techs = []
        for tech in TECH_KEYWORDS:
            pattern = r'\bc\+\+\b' if tech == "c++" else r'\b' + re.escape(tech) + r'\b'
            if re.search(pattern, text_lower):
                job_techs.append(tech)
                tech_counts[tech] += 1
        technologies.append(", ".join(job_techs))
        
    df['Seniority'] = levels
    df['Technologies'] = technologies
    
    # Save the processed data
    output_file = "ai_engineer_jobs_linkedin_processed.csv"
    df.to_csv(output_file, index=False)
    print(f"\nSaved processed data with Seniority and Technologies columns to {output_file}\n")
    
    # Sort the results by frequency
    sorted_tech = tech_counts.most_common()
    
    # Print the results
    print("--- TOP TECHNOLOGIES IN AI ENGINEER JOBS ---")
    print(f"{'Technology':<20} | {'Job Count':<10} | {'Percentage'}")
    print("-" * 50)
    
    for tech, count in sorted_tech:
        percentage = (count / total_jobs) * 100
        # Capitalize for nicer printing, handling special cases
        display_name = "C++" if tech == "c++" else tech.title()
        if tech in ["aws", "gcp", "sql", "llm", "rag"]: 
            display_name = tech.upper()
            
        print(f"{display_name:<20} | {count:<10} | {percentage:.1f}%")

    # Print Seniority Results
    print("\n--- SENIORITY LEVELS ---")
    print(f"{'Level':<25} | {'Job Count':<10} | {'Percentage'}")
    print("-" * 55)
    
    for level, count in level_counts.most_common():
        percentage = (count / total_jobs) * 100
        print(f"{level:<25} | {count:<10} | {percentage:.1f}%")

if __name__ == "__main__":
    extract_tech_stack("ai_engineer_jobs_linkedin.csv")
