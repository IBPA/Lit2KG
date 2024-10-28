# API configuration.
NCBI_API_KEY = ""

# Path configuration.
PATH_CACHE_DIR = "/mnt/data/shared/cache/huggingface/hub"

# Model configuration.
SENTENCE_FILTERER = "meta-llama/Llama-3.1-70B-Instruct"
# SENTENCE_FILTERER = "meta-llama/Meta-Llama-3.1-8B-Instruct"
QUANTIZATION_BITS = 4

# Prompting configuration.
SYSTEM_PROMPT = (
    "You are an assistant for sentence filtration.\n"
    "You are given a sentence and a filtration criteria.\n"
    "Answer exactly 'True' if the sentence passes the criteria, 'False' otherwise.\n"
    "You can also answer 'I don't know' if you are unsure."
)
USER_PROMPT = (
    "Sentence:{}\n"
    "Criteria:{}\n"
)
TORCH_DTYPE = 'torch.bfloat16'
MAX_NEW_TOKENS = 10
TEMPERATURE = 0.6
TOP_P = 0.9