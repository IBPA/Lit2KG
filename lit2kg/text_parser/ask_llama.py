import argparse
from glob import glob
from typing import List, Optional
import sys

import fire
from llama import Llama, Dialog
import pandas as pd


DEFAULT_PREMISE_FILEPATH = '../../outputs/text_parser/filtered_sentences/result_*.tsv'
DEFAULT_CKPT_DIR = '../../models/llama/llama-2-7b-chat/'
DEFAULT_TOKENIZER_PATH = '../../models/llama/tokenizer.model'
DEFAULT_TEMPERATURE = 0.6
DEFAULT_TOP_P = 0.9
DEFAULT_MAX_SEQ_LEN = 512
DEFAULT_MAX_BATCH_SIZE = 6
DEFAULT_MAX_GEN_LEN = None


"""
"""



EXTRACTION_SYSTEM_CONTENT = \
"""
You will be given a sentence from a scientific literature.
Your task is to extract food, chemical compounds, and its concentration from the sentence.
Extract the information in the following JSON format:
[
    {
        "food": "food name",
        "chemical_compounds": [
            {
                "name": "chemical compound name",
                "concentration": "concentration of the chemical compound"
            }
        ]
    }
]
Food and name of the chemical compound are required, but concentraion can be set to None if not found.
If no food and chemical compound is found, return an empty list.
"""

EXTRACTION_SYSTEM_MESSAGE = {
    'role': 'system',
    'content': EXTRACTION_SYSTEM_CONTENT,
}


CLASSIFICATION_SYSTEM_CONTENT = \
"""
You will be given a sentence from a scientific literature.
Your task is to True if the sentence mentions both food and chemical compounds, and False otherwise.
"""


CLASSIFICATION_SYSTEM_MESSAGE = {
    'role': 'system',
    'content': CLASSIFICATION_SYSTEM_CONTENT,
}


def parse_argument() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='')

    parser.add_argument(
        '--premise_filepath',
        type=str,
        default=DEFAULT_PREMISE_FILEPATH,
        help='Filepath containing the premises',
    )

    parser.add_argument(
        '--ckpt_dir',
        type=str,
        default=DEFAULT_CKPT_DIR,
        help='The directory containing checkpoint files for the pretrained model.',
    )

    parser.add_argument(
        '--tokenizer_path',
        type=str,
        default=DEFAULT_TOKENIZER_PATH,
        help='The path to the tokenizer model used for text encoding/decoding.',
    )

    parser.add_argument(
        '--temperature',
        type=float,
        default=DEFAULT_TEMPERATURE,
        help='The temperature value for controlling randomness in generation.',
    )

    parser.add_argument(
        '--top_p',
        type=float,
        default=DEFAULT_TOP_P,
        help='The top-p sampling parameter for controlling diversity in generation.',
    )

    parser.add_argument(
        '--max_seq_len',
        type=int,
        default=DEFAULT_MAX_SEQ_LEN,
        help='The maximum sequence length for input prompts.',
    )

    parser.add_argument(
        '--max_batch_size',
        type=int,
        default=DEFAULT_MAX_BATCH_SIZE,
        help='The maximum batch size for generating sequences.',
    )

    parser.add_argument(
        '--max_gen_len',
        type=int,
        default=DEFAULT_MAX_GEN_LEN,
        help='The maximum length of generated sequences. If None, it will be set to the model\'s max sequence length.',
    )

    return parser.parse_args()


# TODO
# change this to yield iterator instead of return
def read_premise_filepaths(filepath) -> List[str]:
    filepaths = glob(filepath)
    return filepaths


def main():
    args = parse_argument()

    premise_filepaths = read_premise_filepaths(args.premise_filepath)

    generator = Llama.build(
        ckpt_dir=args.ckpt_dir,
        tokenizer_path=args.tokenizer_path,
        max_seq_len=args.max_seq_len,
        max_batch_size=args.max_batch_size,
    )

    for filepath in premise_filepaths:
        print('filepath:', filepath)
        df = pd.read_csv(filepath, sep='\t', keep_default_na=False)

        for idx, row in df.iterrows():
            # dialog = [
            #     CLASSIFICATION_SYSTEM_MESSAGE,
            #     {
            #         'role': 'user',
            #         'content': row['sentence'],
            #     },
            # ]

            dialog = [
                CLASSIFICATION_SYSTEM_MESSAGE,
                {
                    'role': 'user',
                    'content': 'You will be given a sentence from a scientific literature. Your task is to True if the sentence mentions both food and chemical compounds, and False otherwise. The correlation between neutron fluence, Cu content and ΔRTNDT of some data is shown in Fig.',
                },
            ]

            dialogs = [dialog]

            results = generator.chat_completion(
                dialogs,
                max_gen_len=args.max_gen_len,
                temperature=args.temperature,
                top_p=args.top_p,
            )

            for dialog, result in zip(dialogs, results):
                for msg in dialog:
                    print(f"{msg['role'].capitalize()}: {msg['content']}\n")

                print(
                    f"> {result['generation']['role'].capitalize()}: {result['generation']['content']}"
                )
                print("\n==================================\n")

            if idx == 3:
                break

        break

if __name__ == '__main__':
    main()
