#!/bin/bash

# python train_prod_model.py \
#     ../../data/FoodAtlas/sentence_filtering/annotated_binary/all.tsv \
#     ../../outputs/text_parser/filtered_sentences/to_predict.tsv \
#     biobert \
#     ../../outputs/filter_sentences/production \
#     --batch-size 32 \
#     --learning-rate 5e-5 \
#     --nums-epoch 9 \
#     --seeds 530

python train_prod_model.py \
    ../../data/FoodAtlas/sentence_filtering/annotated_binary/all.tsv \
    ../../data/FoodAtlas/sentence_filtering/to_predict/premises_from_foodatlas_v1_litsense.tsv \
    biobert \
    ../../outputs/filter_sentences/production_litsense \
    --batch-size 32 \
    --learning-rate 5e-5 \
    --nums-epoch 9 \
    --seeds 530
