import time
import json
import random
import numpy as np
import argparse
import os
from google import genai
from google.genai import types
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

def upload_video(args):
    path, client, existing_files = args
    
    # Check if file already exists
    filename = os.path.basename(path)
    if filename in existing_files:
        print(f"Skipping upload for '{filename}' (Already exists).")
        return {"file_obj": existing_files[filename], "original_name": path}

    try:
        print(f"Uploading {path}...")
        # Add display_name to ensure we can identify the file later
        file_obj = client.files.upload(file=path, config={"display_name": filename})

        while file_obj.state.name == "PROCESSING":
            time.sleep(5)
            file_obj = client.files.get(name=file_obj.name)

        if file_obj.state.name != "ACTIVE":
            print(f"'{path}' upload failed (State: {file_obj.state.name})")
            return None

        print(f"Video Ready!, URI: {file_obj.uri}")
        return {"file_obj": file_obj, "original_name": path}

    except Exception as e:
        print(f"Error occured during uploading({path}): {e}")
        return None

def process_batch(batch_videos, client, args, user_config, video_to_prompts, existing_files):
    # Upload batch
    with ThreadPoolExecutor(max_workers=5) as executor:
        upload_args = [(path, client, existing_files) for path in batch_videos]
        results = executor.map(upload_video, upload_args)

    uploaded_files = [result for result in results if result is not None]
    
    # Process hallucination detection for this batch
    failed_videos_in_batch = set()
    with open(args.output_jsonl, "a", encoding="utf-8") as f_out, \
         open(args.failed_output, "a", encoding="utf-8") as f_err:
        

        for video in uploaded_files:
            original_path = video['original_name']
            task_data = video_to_prompts.get(original_path, [])
            
            print(f"Processing tasks for '{original_path}' ({len(task_data)} prompts)")

            for task in task_data:
                prompt = task['prompt']
                captioner = task['captioner']
                try:
                    generate_config = types.GenerateContentConfig(
                        temperature=user_config.get("temperature"),
                        top_k=user_config.get("top_k"),
                        seed=user_config.get("seed"),
                        max_output_tokens=user_config.get("max_output_tokens"),
                        media_resolution=user_config.get("media_resolution"),
                        thinking_config=types.ThinkingConfig(thinking_level=user_config.get("thinking_level"))
                    )
                    
                    # Control fps to be extracted from the video
                    video_part = types.Part(
                        file_data=types.FileData(
                            file_uri=video["file_obj"].uri,
                            mime_type=video["file_obj"].mime_type
                        ),
                        
                        video_metadata=types.VideoMetadata(fps=args.fps)
                    )

                    response = client.models.generate_content(
                        model=f"{args.model}",
                        contents=[video_part, prompt], 
                        config=generate_config,
                    )

                    if not response or not response.text:
                        raise ValueError("Response is empty or None")

                    result = {
                        "model_name": args.model,
                        "video_id": original_path,
                        "captioner": captioner,
                        "prompt": prompt,
                        "response": response.text
                    }

                    f_out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    f_out.flush()
                    print(f"Task completed for one prompt of '{original_path}' (Captioner: {captioner}).")

                except Exception as e:
                    print(f"Error during processing '{original_path}': {e}")
                    result = {
                        "model_name": args.model,
                        "video_id": original_path,
                        "captioner": captioner,
                        "prompt": prompt,
                        "response": f"Error: {e}"
                    }
                    f_out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    f_out.flush()
                    if original_path not in failed_videos_in_batch:
                        f_err.write(original_path + "\n")
                        f_err.flush()
                        failed_videos_in_batch.add(original_path)

    # Cleanup: Delete files in this batch from server to free up space
    print("\nCleaning up batch files from server...")
    for video in uploaded_files:
        try:
            client.files.delete(name=video['file_obj'].name)
            print(f"Deleted {video['file_obj'].name}")
        except Exception as e:
            print(f"Failed to delete {video['file_obj'].name}: {e}")

def main():
    parser = argparse.ArgumentParser(description="A script to perform video hallucination detection using the Gemini API.")
    parser.add_argument("--api-key", required=True, help="Google AI API key")
    parser.add_argument("--input-json", default="./prompts_data/L1_500_labeling_with_prompt.json", help="JSON file containing video paths and prompts")
    parser.add_argument("--config-file", default="config.json", help="JSON file containing the Generation Config")
    parser.add_argument("--output-jsonl", default="haldec_output.jsonl", help="JSONL file name to save the results")
    parser.add_argument("--failed-output", default="failed_videos.txt", help="Text file to save paths of failed videos")
    parser.add_argument("--model", default="gemini-3-flash-preview", help="Name of the Gemini model to use")
    parser.add_argument("--batch-size-gb", type=float, default=18.0, help="Approximate batch size limit in GB")
    parser.add_argument("--fps", type=float, default=1, help="Video extraction fps")
    args = parser.parse_args()

    # Seed
    random.seed(42)
    np.random.seed(42)

    # Client
    client = genai.Client(api_key=args.api_key)

    # Get Input Data
    with open(args.input_json, "r", encoding="utf-8") as f:
        input_data = json.load(f)
    
    video_to_prompts = defaultdict(list)
    video_paths = []
    seen_videos = set()
    
    for item in input_data:
        v_url = item['video_url']
        video_to_prompts[v_url].append({
            'prompt': item['prompt'],
            'captioner': item.get('captioner', 'unknown')
        })
        if v_url not in seen_videos:
            video_paths.append(v_url)
            seen_videos.add(v_url)
            
    print(f"'{args.input_json}': {len(video_paths)} unique videos and {len(input_data)} total prompts.")

    # Get Generation Config
    with open(args.config_file, "r", encoding="utf-8") as f:
        user_config = json.load(f)

    # Initial check of existing files
    print("Checking existing files on server...")
    existing_files = {}
    try:
        existing_files = {f.display_name: f for f in client.files.list() if f.state.name == "ACTIVE"}
        print(f"Found {len(existing_files)} active files.")
    except Exception as e:
        print(f"Could not list existing files: {e}")

    # Group videos into batches based on size (approximate)
    batches = []
    current_batch = []
    current_batch_size = 0
    MAX_BATCH_SIZE_BYTES = args.batch_size_gb * 1024 * 1024 * 1024  # GB to Bytes

    for path in video_paths:
        try:
            file_size = os.path.getsize(path)
        except OSError:
            # If path doesn't exist locally, we can't get size. 
            print(f"Warning: Could not get size for {path}. Assuming 100MB.")
            file_size = 100 * 1024 * 1024
        
        if current_batch_size + file_size > MAX_BATCH_SIZE_BYTES:
            if current_batch:
                batches.append(current_batch)
            current_batch = [path]
            current_batch_size = file_size
        else:
            current_batch.append(path)
            current_batch_size += file_size

    if current_batch:
        batches.append(current_batch)

    print(f"Split {len(video_paths)} videos into {len(batches)} batches (Limit: {args.batch_size_gb} GB).")
    print(f"Results will be appended to {args.output_jsonl}")

    # Process each batch
    for i, batch in enumerate(batches):
        print(f"\nProcessing Batch {i+1}/{len(batches)} ({len(batch)} videos)...")
        process_batch(batch, client, args, user_config, video_to_prompts, existing_files)
        
        # Refresh existing files list
        try:
           existing_files = {f.display_name: f for f in client.files.list() if f.state.name == "ACTIVE"}
        except:
           existing_files = {}

    print(f"\nAll tasks processed.")


if __name__ == "__main__":
    main()
