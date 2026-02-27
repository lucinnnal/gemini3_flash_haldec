#!/bin/bash

# Type Google AI API.
# https://makersuite.google.com/app/apikey
API_KEY="YOUR-API-KEY"

# gemini_haldec.py script run for hallucination detection
python gemini_haldec.py \
    --api-key "${API_KEY}" \
    --input-json "./prompts_data/L1_500_labeling_with_prompt.json" \
    --config-file "./configs/config.json" \
    --output-jsonl "haldec_output.jsonl" \
    --fps 1 \
    --model "gemini-3-flash-preview"
