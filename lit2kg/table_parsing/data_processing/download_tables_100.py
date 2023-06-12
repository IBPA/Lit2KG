import os
import json

import pandas as pd
from Bio import Entrez
from tqdm import tqdm

Entrez.email = 'fzli@ucdavis.edu'


def extract_tables(record):
    tables = []

    if 'floats-group' in record:
        floats = record['floats-group']
        for float_ in floats:
            if 'table' in float_:
                tables += [float_]

    return tables


if __name__ == '__main__':
    N_PAPERS = 100  # Test run.

    with open("outputs/data_processing/pmcids.txt", 'r') as f:
        pmcids = f.read().splitlines()
    pmcids = sorted(pmcids[:N_PAPERS])

    # with Entrez.efetch(db='pmc', id=pmcids, usehistory='y') as h:
    #     records = Entrez.read(h)

    # for i, record in tqdm(enumerate(records), total=len(records)):
    #     with open(
    #             f"outputs/data_processing/efetch/{pmcids[i]}.json", 'w'
    #             ) as f:
    #         json.dump(record, f, ensure_ascii=False, indent=4)

    # pmcids_with_tables = []

    rows = []
    for pmcid in pmcids:
        with open(f"outputs/data_processing/efetch/{pmcid}.json", 'r') as f:
            record = json.load(f)

        tables = extract_tables(record)

        # with open(f"outputs/data_processing/tables/{pmcid}.json", 'w') as f:
        #     json.dump(tables, f, ensure_ascii=False, indent=4)

        rows += [{
            'pmcid': pmcid,
            'n_tables_pred': len(tables),
            'n_tables_true': None,
        }]

    pd.DataFrame(rows).to_csv(
        "annotation.csv", index=False
    )
