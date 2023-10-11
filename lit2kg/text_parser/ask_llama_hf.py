from transformers import AutoTokenizer
import transformers
import torch

model = "meta-llama/Llama-2-7b-chat-hf"

tokenizer = AutoTokenizer.from_pretrained(model)
pipeline = transformers.pipeline(
    "text-generation",
    model=model,
    torch_dtype=torch.float16,
    device_map="auto",
)

SENTENCE = \
"""
The correlation between neutron fluence, Cu content and ΔRTNDT of some data is shown in Fig.
Given the above sentence from a scientific literature return True if the sentence mentions both food and chemical compounds, and False otherwise.
"""

sequences = pipeline(
    # 'I liked "Breaking Bad" and "Band of Brothers". Do you have any recommendations of other shows I might like?\n',
    SENTENCE,
    do_sample=True,
    temperature=0.1,
)
for seq in sequences:
    print(f"Result: {seq['generated_text']}")
