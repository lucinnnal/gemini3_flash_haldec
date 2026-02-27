# Gemini Video Captioning Tool

A simple tool to generate video captions using the Google Gemini API. (Video only setting)

## 1. Setup

1.  **Get an API Key:**
    Obtain your API key from [Google AI Studio](https://aistudio.google.com/api-keys).

2.  **Install Dependencies:**
    ```bash
    conda create -n gemini_captioning
    conda activate gemini_captioning
    pip install -r requirements.txt
    ```

3.  **Remove Audio & Prepare Video List:**
    - Place your original videos in the `sample_video/` folder or another directory.
    - Remove audio track in original video files
    ```bash
    bash remove_mp4_audio.sh <original video folder> <audio removed video folder>
    ```
    - Edit `video_list.txt` to include the full path for each video file, with one path per line.
    ```bash
    find ./audio_removed -type f > video_list.txt
    ```

4.  **Set API Key:**
    - Open the `run_gemini_captioning.sh` script.
    - Replace the placeholder API key with your own key inside the script:
      ```bash
      API_KEY="YOUR_API_KEY_HERE"
      ```

## 2. Run Captioning

Execute the script to start generating captions:
```bash
bash run_gemini_captioning.sh
```
The results will be saved to `caption_output.jsonl`.

## Configuration Files
-   `configs/config.json`: Contains generation configuration settings (e.g., `temperature`, `top_k`, `seed`) for the Gemini model.
-   `configs/prompts.json`: Defines a list of prompts used when generating video captions.

## References
- file api: https://ai.google.dev/gemini-api/docs/files?hl=ko 
- cookbook: https://colab.research.google.com/github/google-gemini/cookbook/blob/main/quickstarts/Get_started.ipynb?hl=ko#templateParams=%7B%22MODEL_ID%22%3A%20%22gemini-3-pro-preview%22%7D&sandboxMode=true&scrollTo=VTzuBfHyWAg5 
- Basic Spec: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/3-flash?hl=ko
- Developer guide: https://ai.google.dev/gemini-api/docs/gemini-3?hl=ko
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/get-started-with-gemini-3?hl=ko
- Parameters: https://ai.google.dev/gemini-api/docs/prompting-strategies?hl=ko#model-parameters  