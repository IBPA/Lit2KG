#!/bin/bash

# python query_openai.py \
#     --input=../../outputs/filter_sentences/production_text_parser/seed_530/predicted.tsv \
#     --output=../../outputs/query_openai/text_parser_predicted.pkl

# for evaluation
python query_openai.py \
    --input=../../data/FoodAtlas/v1/to_query_without_concentration.tsv \
    --output=../../outputs/query_openai/evaluation_without_gpt4.pkl
