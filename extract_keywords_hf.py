import os
import pandas as pd
import time
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from tqdm import tqdm
from huggingface_hub.utils import HfHubHTTPError

# Load environment variables
load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_TOKEN or HF_TOKEN == "your_huggingface_token_here":
    print("\n❌ Error: HF_TOKEN not found or not set.")
    print("Please open the '.env' file and replace 'your_huggingface_token_here' with your actual Hugging Face API token.")
    print("You can get a free token from: https://huggingface.co/settings/tokens")
    exit(1)

# We will use a fast, smart instruct model
MODEL_ID = "Qwen/Qwen2.5-72B-Instruct"
client = InferenceClient(model=MODEL_ID, token=HF_TOKEN)

def extract_tools(description):
    """Ask the LLM to extract programming languages, tools, and frameworks."""
    prompt = f"""You are an AI recruitment assistant. Your task is to extract ONLY the programming languages, software tools, frameworks, and cloud platforms mentioned in the job description below.
Rules:
- Output ONLY a comma-separated list of the technologies (e.g. "Python, AWS, PyTorch, Docker").
- Do not output full sentences or explanations.
- If no tools are mentioned, output "None".

Job Description:
{description[:2000]}"""

    try:
        response = client.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50, 
            temperature=0.1
        )
        # Clean up the output
        result = response.choices[0].message.content.strip()
        if "None" in result: return ""
        return result
    except HfHubHTTPError as e:
        if e.response.status_code == 429:
            print("\n⚠️ Rate Limit Exceeded (429). Waiting 30 seconds before retrying...")
            time.sleep(30)
            return extract_tools(description) # Retry once
        elif e.response.status_code == 403:
            print("\n❌ API Error 403: Your token does not have permission to use the Inference API.")
            print("Please go to https://huggingface.co/settings/tokens, create a new Fine-grained token, and make sure to check the box for 'Make calls to the serverless Inference API'.")
            exit(1)
        else:
            print(f"\nAPI Error: {e}")
            return ""
    except Exception as e:
        print(f"\nError: {e}")
        return ""

def main():
    input_file = "ai_engineer_jobs_linkedin_processed.csv"
    print(f"Loading data from {input_file}...")
    
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"File {input_file} not found. Please run the original scraper/analysis first.")
        return

    # Add column if it doesn't exist
    if 'LLM_Technologies' not in df.columns:
        df['LLM_Technologies'] = None

    print(f"Using Hugging Face Model: {MODEL_ID}")
    print("Starting LLM Keyword Extraction. (This may take a while depending on rate limits)...\n")

    # We will process rows that haven't been processed yet
    unprocessed_idx = df[df['LLM_Technologies'].isnull()].index
    
    if len(unprocessed_idx) == 0:
        print("All jobs have already been processed by the LLM!")
        return

    save_interval = 10
    
    for count, idx in enumerate(tqdm(unprocessed_idx, desc="Extracting Keywords")):
        desc = df.at[idx, 'description']
        
        if not isinstance(desc, str) or len(desc.strip()) < 10:
            df.at[idx, 'LLM_Technologies'] = ""
            continue
            
        # Extract tools using LLM
        tools = extract_tools(desc)
        df.at[idx, 'LLM_Technologies'] = tools
        
        # Sleep slightly to avoid hammering the free API
        time.sleep(1.5)
        
        # Save progress every N rows so we don't lose data if it crashes or we stop it
        if (count + 1) % save_interval == 0:
            df.to_csv(input_file, index=False)
            
    # Final save
    df.to_csv(input_file, index=False)
    print(f"\n✅ Finished! Data saved to {input_file}.")
    print("The 'LLM_Technologies' column is now populated.")

if __name__ == "__main__":
    main()
