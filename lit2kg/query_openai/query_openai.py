import argparse
import os
from pathlib import Path
import sys

from openai import OpenAI
from tqdm import tqdm
import pandas as pd

from secret import OPENAI_API_KEY, ORGANIZATION_ID

# MODEL = 'gpt-3.5-turbo-1106'
# CHAT_PRICING_INPUT = 0.0010  # $0.0010 / 1k tokens
# CHAT_PRICING_OUTPUT = 0.0020  # $0.0020 / 1k tokens

# INSTRUCTION = \
#     'Given a sentence, extract in CSV format the following fields: food, food part, chemical compound, and chemical compound concentration. ' + \
#     'Food and chemical compound fields must exist to be a valid entry. ' + \
#     'Food part and chemical compound concentration fields can be left empty if not found. ' + \
#     'Do not return anything if none found. ' + \
#     'For example, given a sentence ' + \
#     '"Total phenols and flavonoids in the olive leaf extract were 169.10 ± 0.57 mg/g and 98.15 ± 0.7 mg/g, respectively."' + \
#     'extract the following: \n' + \
#     'olive, leaf, phenols, 169.10 ± 0.57 mg/g\n' + \
#     'olive, leaf, flavonoids, 98.15 ± 0.7 mg/g\n' + \
#     '\n\nSentence: '


MODEL = 'gpt-4'
CHAT_PRICING_INPUT = 0.03  # $0.03 / 1k tokens
CHAT_PRICING_OUTPUT = 0.06  # $0.06 / 1k tokens

INSTRUCTION = \
    'Given a sentence, extract in CSV format the following: food, food part, chemical, and chemical concentration. ' + \
    'Food and chemical must exist to be a valid entry. ' + \
    'Food part and chemical concentration can be left empty if not found. ' + \
    'Do not return anything if none found. ' + \
    'Oil should be included in the food, not food part. ' + \
    'For example, given a sentence ' + \
    '"Total phenols and flavonoids in the olive leaf extract were 169.10 ± 0.57 mg/g and 98.15 ± 0.7 mg/g, respectively."' + \
    'extract the following: \n' + \
    'olive, leaf, phenols, 169.10 ± 0.57 mg/g\n' + \
    'olive, leaf, flavonoids, 98.15 ± 0.7 mg/g\n' + \
    '\n\nSentence: '

# # this instruction was used for benchmark testing of 100 sentences without concentration value.
# INSTRUCTION = \
#     'Given a sentence, extract in CSV format the following: food, food part, and chemical. ' + \
#     'Food and chemical must exist to be a valid entry. ' + \
#     'Food part can be left empty if not found. ' + \
#     'Do not return anything if none found. ' + \
#     'Oil should be included in the food, not food part. ' + \
#     'For example, given a sentence ' + \
#     '"Olive leaf extract contains phenols and flavonoids."' + \
#     'extract the following: \n' + \
#     'olive, leaf, phenols\n' + \
#     'olive, leaf, flavonoids\n' + \
#     '\n\nSentence: '


def parse_argument():
    parser = argparse.ArgumentParser(description="")

    parser.add_argument(
        '--input',
        type=str,
        required=True,
        help='.tsv file containing one premise for each line.',
    )

    parser.add_argument(
        '--output',
        type=str,
        required=True,
        help='Output file.',
    )

    args = parser.parse_args()
    return args


def parse_input(filepath):
    df = pd.read_csv(filepath, sep='\t', keep_default_na=False)
    print(f'Original input shape: {df.shape}')

    # # criteria for filtering out relevant inputs
    # df.sort_values('prob', ascending=False, inplace=True, ignore_index=True)
    # df = df[df['prob'] >= 0.90]
    # print(f'df.shape: {df.shape}')
    # df = df.head(150000)
    # print(f'df.shape: {df.shape}')

    return df


def parse_output(filepath):
    if os.path.isfile(filepath):
        df_output = pd.read_pickle(filepath)
        print(f'Found output file. Appending...')
        return df_output
    else:
        print(f'No output file found.')
        return None


def main():
    args = parse_argument()

    df = parse_input(args.input)
    Path(args.output).parent.mkdir(exist_ok=True, parents=True)
    df_output = parse_output(args.output)

    if df_output is not None:
        assert set(df.columns.tolist() + ['response']) == set(df_output.columns.tolist())
    else:
        df_output = pd.DataFrame(columns=df.columns.tolist() + ['response'])

    prompt_tokens = []
    completion_tokens = []
    pbar = tqdm(df.iterrows(), total=df.shape[0])

    client = OpenAI(
        organization=ORGANIZATION_ID,
        api_key=OPENAI_API_KEY,
    )

    try:
        for idx, row in pbar:
            sentence = row['sentence']

            if sentence in df_output['sentence'].tolist():
                continue

            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        'role': 'user',
                        'content': INSTRUCTION + f'"{sentence}"',
                    }
                ],
                temperature=0.1,
                max_tokens=256,
            )

            row['response'] = '"' + response.choices[0].message.content + '"'
            df_output = pd.concat([df_output, row.to_frame().T])

            # debug
            if True:
                print(sentence)
                print(response.choices[0].message.content)

            prompt_tokens.append(response.usage.prompt_tokens)
            completion_tokens.append(response.usage.completion_tokens)

            # calculate cost
            if idx != 0 and idx % 5 == 0:
                cur_input_cost = (sum(prompt_tokens) / 1000) * CHAT_PRICING_INPUT
                cur_output_cost = (sum(completion_tokens) / 1000) * CHAT_PRICING_OUTPUT
                cur_cost = cur_input_cost + cur_output_cost
                approx_total_cost = (df.shape[0] / idx) * cur_cost

                print(
                    f'Total ${cur_cost:.2f}) used so far.'
                    f'Approximated total cost is ${approx_total_cost:.2f}.'
                )
    except:
        print('An exception occured!')
        df_output.to_pickle(args.output)

    df_output.to_pickle(args.output)
    df_output.to_csv(args.output + '.csv', index=False)


if __name__ == '__main__':
    main()
