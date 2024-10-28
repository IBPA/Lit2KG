# -*- coding: utf-8 -*-
"""rag/_model.py.

The main class definition for the RAGModel.

Authors:
    Fangzhou Li - fzli@ucdavis.edu

Todo:
    * Chunking text should be a configurable module.

"""
import logging

import torch  # noqa
import transformers
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

from .. import config

transformers.logging.set_verbosity_error()

logger = logging.getLogger(__name__)


class SentenceFilterer:
    """
    """
    def __init__(self):
        self._read_config()
        self._load_model()

    def _read_config(self):
        """Private function. Read the configuration file. See the config.py file for
        more information.

        """
        # Model configuration.
        self._cache_dir = config.PATH_CACHE_DIR
        self._model_name = config.SENTENCE_FILTERER
        self._torch_dtype = config.TORCH_DTYPE
        self._quantization_bits = config.QUANTIZATION_BITS

        # Prompting configuration.
        self._system_prompt = config.SYSTEM_PROMPT
        self._user_prompt = config.USER_PROMPT
        self._max_new_tokens = config.MAX_NEW_TOKENS
        self._temperature = config.TEMPERATURE
        self._top_p = config.TOP_P

    def _check_config(self) -> None:
        """TODO.
        """
        assert self._quantization_bits in [4, 8, None], (
            f"Quantization bits {self._quantization_bits} not supported."
        )

    def _load_model(self) -> None:
        """Private function. Load the models and tokenizer.

        Attibutes:
            _model (AutoModelForCausalLM): The model.
            _tokenizer (AutoTokenizer): The tokenizer.

        """
        if self._quantization_bits == 4:
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
            )
        elif self._quantization_bits == 8:
            quantization_config = BitsAndBytesConfig(
                load_in_8bit=True,
            )
        else:
            quantization_config = None

        self._model = AutoModelForCausalLM.from_pretrained(
            self._model_name,
            torch_dtype=eval(self._torch_dtype),
            quantization_config=quantization_config,
            device_map='auto',
            cache_dir=self._cache_dir,
        )
        self._tokenizer = AutoTokenizer.from_pretrained(
            self._model_name,
        )

    def generate(self, prompt: str) -> bool:
        """
        """
        if 'meta-llama' in self._model_name:
            # As recommended by LLaMA-3
            TERMINATORS = [
                self._tokenizer.eos_token_id,
                self._tokenizer.convert_tokens_to_ids('<|eot_id|>')
            ]
        else:
            raise NotImplementedError

        messages = [
            {'role': 'system', 'content': self._system_prompt},
            {'role': 'user', 'content': prompt},
        ]
        input_ids = self._tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            return_tensors='pt',
        ).to(self._model.device)
        outputs = self._model.generate(
            input_ids=input_ids,
            eos_token_id=TERMINATORS,
            do_sample=True,
            max_new_tokens=self._max_new_tokens,
            temperature=self._temperature,
            top_p=self._top_p,
        )
        response = outputs[0][input_ids.shape[-1]:]

        return self._tokenizer.decode(response, skip_special_tokens=True)

    def filter(self, sentence: str, criteria: str) -> str:
        """Filter the sentence based on a given criteria.

        Args:
            sentence (str): The sentence.
            criteria (str): The filtering criteria.

        Returns:
            str: The generated response.

        """
        prompt = self._user_prompt.format(sentence, criteria)

        return self.generate(prompt)
