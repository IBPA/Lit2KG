# -*- coding: utf-8 -*-
"""Script to download all the pmcids for table parsing.

Authors:
    Fangzhou Li - fzli@ucdavis.edu

Todo:
    * None.

"""
import pandas as pd


if __name__ == '__main__':
    data = pd.read_csv("data/evidence.txt", sep='\t', low_memory=False)
    pmcids = data['pmcid'].dropna().unique()
    pmcids = [x.split('PMC')[-1] for x in pmcids]

    with open("outputs/data_processing/pmcids.txt", 'w') as f:
        f.write('\n'.join(pmcids))
