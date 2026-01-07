import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

MODEL_PATH = r"P:\Projects\Infynd\LLM\models\qwen2.5-7b"

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True,
    llm_int8_enable_fp32_cpu_offload=True  # 🔑 IMPORTANT
)

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    local_files_only=True,
    trust_remote_code=True
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    device_map="auto",
    quantization_config=bnb_config,
    local_files_only=True,
    trust_remote_code=True
)

print("Model loaded")
print("Main device:", next(model.parameters()).device)


# from transformers import AutoTokenizer, AutoModelForCausalLM

# MODEL_PATH = r"P:\Projects\Infynd\LLM\models\qwen2.5-7b"

# tokenizer = AutoTokenizer.from_pretrained(
#     MODEL_PATH,
#     trust_remote_code=True,
#     local_files_only=True
# )

# model = AutoModelForCausalLM.from_pretrained(
#     MODEL_PATH,
#     device_map="auto",
#     load_in_4bit=True,
#     trust_remote_code=True,
#     local_files_only=True
# )

# print("Model loaded successfully")
