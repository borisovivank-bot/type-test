import os
import json

DATA_DIR = "data"
MASTER_FILE = os.path.join(DATA_DIR, "all_submissions.json")

def merge_json_files():
    all_data = []
    
    # Load existing master file if it exists
    if os.path.exists(MASTER_FILE):
        with open(MASTER_FILE, 'r', encoding='utf-8') as f:
            try:
                all_data = json.load(f)
            except json.JSONDecodeError:
                all_data = []
    
    # Files to process (individual ones)
    files = [f for f in os.listdir(DATA_DIR) if f.startswith("user_") and f.endswith(".json")]
    
    for filename in files:
        file_path = os.path.join(DATA_DIR, filename)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                all_data.append(data)
            # Remove the original file after merging
            os.remove(file_path)
            print(f"✅ Merged and removed: {filename}")
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")
            
    # Save the combined data
    with open(MASTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, ensure_ascii=False, indent=4)
    
    print(f"🏆 Total submissions in {MASTER_FILE}: {len(all_data)}")

if __name__ == "__main__":
    merge_json_files()
