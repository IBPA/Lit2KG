#!/bin/bash

python run_grid_search.py \
    ../../data/FoodAtlas/sentence_filtering/annotated_binary/train.tsv \
    ../../data/FoodAtlas/sentence_filtering/annotated_binary/val.tsv \
    biobert \
    ../../outputs/filter_sentences/grid_search \
    --batch-sizes 16,32 \
    --learning-rates 2e-5,5e-5 \
    --nums-epochs 3,6,9,12,15 \
    --seeds 530
