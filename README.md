# Gemini Video Hallucination Detection Tool

A simple tool to perform video hallucination detection using the Google Gemini API. (Video only setting)

## 1. Setup

1.  **Get an API Key:**
    Obtain your API key from [Google AI Studio](https://aistudio.google.com/api-keys).

2.  **Install Dependencies:**
    ```bash
    conda create -n gemini_haldec
    conda activate gemini_haldec
    pip install -r requirements.txt
    ```

3.  **Prepare Input Data:**
    - Place your input JSON file (e.g., `L1_500_labeling_with_prompt.json`) in the `prompts_data/` folder.
    - Ensure the JSON contains `video_url` and `prompt` fields.

4.  **Set API Key:**
    - Open the `run_gemini_haldec.sh` script.
    - Replace the placeholder API key with your own key inside the script:
      ```bash
      API_KEY="YOUR_API_KEY_HERE"
      ```

## 2. Run Hallucination Detection

Execute the script to start the task:
```bash
bash run_gemini_haldec.sh
```
The results will be saved to `haldec_output.jsonl`.

## Configuration Files
-   `configs/config.json`: Contains generation configuration settings (e.g., `temperature`, `top_k`, `seed`) for the Gemini model.
-   `prompts_data/`: Contains JSON files with video paths and hallucination detection prompts.

## References
- file api: https://ai.google.dev/gemini-api/docs/files?hl=ko 
- cookbook: https://colab.research.google.com/github/google-gemini/cookbook/blob/main/quickstarts/Get_started.ipynb?hl=ko#templateParams=%7B%22MODEL_ID%22%3A%20%22gemini-3-pro-preview%22%7D&sandboxMode=true&scrollTo=VTzuBfHyWAg5 
- Basic Spec: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/3-flash?hl=ko
- Developer guide: https://ai.google.dev/gemini-api/docs/gemini-3?hl=ko
- https://docs.cloud.google.com/vertex-ai/generative-ai/docs/start/get-started-with-gemini-3?hl=ko
- Parameters: https://ai.google.dev/gemini-api/docs/prompting-strategies?hl=ko#model-parameters
