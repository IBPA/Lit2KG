# -*- coding: utf-8 -*-
"""Script to download tables for table parsing.

Authors:
    Fangzhou Li - fzli@ucdavis.edu

Todo:
    * TODOs

"""
import os
import json

import html_to_json
import pandas as pd
from Bio import Entrez



def _extract_wrapped_tables(body):
    tables = []

    if 'table-wrap' in body:
        tables += body['table-wrap']

    if 'p' in body:
        for p in body['p']:
            start = 0
            while True:
                head = p.find("<table-wrap", start)
                if head == -1:
                    break
                tail = p.find("</table-wrap>", start) + len("</table-wrap>")
                tables += html_to_json.convert(
                    p[head:tail],
                    capture_element_attributes=False,
                )['table-wrap']
                start = tail


    if 'sec' in body:
        for sec in body['sec']:
            tables += _extract_wrapped_tables(sec)

    if 'app-group' in body:
        for app_group in body['app-group']:
            for app in app_group['app']:
                tables += _extract_wrapped_tables(app)

    return tables


def extract_tables(record):
    tables = []

    if 'body' in record:
        tables += _extract_wrapped_tables(record['body'])

    if 'back' in record:
        tables += _extract_wrapped_tables(record['back'])

    if 'floats-group' in record:
        floats = record['floats-group']
        for float_ in floats:
            if 'table' in float_:
                tables += [float_]

    return tables


if __name__ == '__main__':
    Entrez.email = 'fzli@ucdavis.edu'

    N_PAPERS = 1000

    with open("outputs/data_processing/pmcids.txt", 'r') as f:
        pmcids = f.read().splitlines()
    pmcids = sorted(pmcids[:N_PAPERS])

    with Entrez.efetch(db='pmc', id=pmcids, usehistory='y') as h:
        records = Entrez.read(h, validate=False)

    # # For debugging purposes, download the paper.
    # for i, record in enumerate(records):
    #     with open(
    #             f"outputs/data_processing/efetch/{pmcids[i]}.json", 'w'
    #             ) as f:
    #         json.dump(record, f, ensure_ascii=False, indent=4)

    pmcids_failed = []
    rows = []
    for pmcid, record in zip(pmcids, records):
    # for pmcid in pmcids:
        # with open(f"outputs/data_processing/efetch/{pmcid}.json", 'r') as f:
        #     record = json.load(f)

        if not record['front']['article-meta']['article-id']:
            pmcids_failed += [pmcid]
            continue

        tables = extract_tables(record)

        with open(f"outputs/data_processing/tables/{pmcid}.json", 'w') as f:
            json.dump(tables, f, ensure_ascii=False, indent=4)

        rows += [{
            'pmcid': pmcid,
            'n_tables_pred': len(tables),
        }]

    with open("outputs/data_processing/pmcids_failed.txt", 'w') as f:
        f.write('\n'.join(pmcids_failed))
