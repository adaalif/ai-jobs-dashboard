import pandas as pd
from jobspy import scrape_jobs
import os

def main():
    roles = ["AI Engineer", "Data Scientist", "Machine Learning Engineer"]
    regions = [
        "North America", "South America", "Europe", 
        "Asia", "Africa", "Australia"
    ]
    
    print(f"Starting job scraping for {len(roles)} roles across {len(regions)} regions...", flush=True)
    output_file = "ai_engineer_jobs_linkedin.csv"
    
    for role in roles:
        for region in regions:
            print(f"Scraping '{role}' jobs for region: {region}...", flush=True)
            try:
                jobs_df = scrape_jobs(
                    site_name=["linkedin"],
                    search_term=role,
                    location=region,
                    results_wanted=50, # Reduced slightly to avoid immediate LinkedIn bans
                    hours_old=168,
                    country_indeed='USA',
                    linkedin_fetch_description=True
                )
                if jobs_df is not None and not jobs_df.empty:
                    jobs_df['Role'] = role
                    
                    columns_to_keep = [
                        'site', 'job_url', 'job_url_direct', 'title', 'company', 
                        'location', 'date_posted', 'description', 'Role'
                    ]
                    
                    available_columns = [col for col in columns_to_keep if col in jobs_df.columns]
                    jobs_df = jobs_df[available_columns]
                    
                    if 'description' in jobs_df.columns:
                        jobs_df['description'] = jobs_df['description'].str.replace(r'\n+', '\n', regex=True)
                    
                    # Save progressively
                    header = not os.path.exists(output_file)
                    jobs_df.to_csv(output_file, mode='a', index=False, header=header, encoding='utf-8')
                    print(f"-> Saved {len(jobs_df)} jobs.", flush=True)
                    
            except Exception as e:
                print(f"Error scraping {role} in {region}: {e}", flush=True)

    print("\nScraping complete. Deduplicating...", flush=True)
    if os.path.exists(output_file):
        df = pd.read_csv(output_file)
        df = df.drop_duplicates(subset=['job_url'])
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"Total unique jobs found worldwide: {len(df)}.", flush=True)

if __name__ == "__main__":
    main()
