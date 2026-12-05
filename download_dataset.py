import os
import pandas as pd
import requests

data_dir = "backend/app/ml/data"
os.makedirs(data_dir, exist_ok=True)
csv_path = os.path.join(data_dir, "Symptom2Disease.csv")

url = "https://raw.githubusercontent.com/itachi9604/Healthcare-Chatbot/master/Data/Symptom2Disease.csv"
# The official Kaggle Symptom2Disease dataset has two columns: "label" and "text".
# If I can't find the raw url for it, I can use the huggingface datasets library.

try:
    from datasets import load_dataset
    dataset = load_dataset("nileshB/Symptom2Disease")
    df = dataset['train'].to_pandas()
    df.to_csv(csv_path, index=False)
    print("Dataset downloaded using HuggingFace!")
except ImportError:
    print("HuggingFace datasets not installed. Generating synthetic dataset for now.")
    # Or I can try to download from a known raw URL if I search the web...
