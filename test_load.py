from transformers import pipeline
try:
    print("Loading FLAN-T5...")
    pipe = pipeline("text-generation", model="google/flan-t5-small")
    print("SUCCESS")
except Exception as e:
    print(f"FAILED: {e}")
