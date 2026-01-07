from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForCausalLM
from fastapi.middleware.cors import CORSMiddleware
import torch
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

app = FastAPI(title="Phi-3 Mini LLM Server (GPU)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "phi-3-mini")

print("CUDA Available:", torch.cuda.is_available())
print("GPU:", torch.cuda.get_device_name(0))
print("Loading model from:", MODEL_PATH)

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    local_files_only=True,
    trust_remote_code=True
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="cuda",
    torch_dtype=torch.float16,
    local_files_only=True,
    trust_remote_code=True
)

model.eval()

class Prompt(BaseModel):
    text: str
    max_new_tokens: int = 200

@app.get("/")
def root():
    return {
        "status": "Phi-3 Mini LLM running",
        "gpu": torch.cuda.get_device_name(0)
    }

@app.post("/generate")
def generate(prompt: Prompt):
    inputs = tokenizer(
        prompt.text,
        return_tensors="pt"
    ).to("cuda")

    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=prompt.max_new_tokens,
            do_sample=True,
            temperature=0.7,
            use_cache=False  
        )

    response = tokenizer.decode(
        output_ids[0],
        skip_special_tokens=True
    )

    return {"response": response}
