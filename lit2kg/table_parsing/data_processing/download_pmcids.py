import os

from Bio import Entrez

Entrez.email = 'fzli@ucdavis.edu'


if __name__ == '__main__':
    search_query = "((food) OR (fruit) OR (vegetable)) AND ((chemical) OR " \
        "(compound) OR (molecule) OR (nutrient))"

    pmcids = []
    while True:
        retstart = len(pmcids)
        with Entrez.esearch(
                db='pmc',
                term=search_query,
                retstart=retstart,
                retmax=10000,
                usehistory='y',
                ) as h:
            record = Entrez.read(h)
            pmcids += record['IdList']
            if int(record['Count']) <= len(pmcids):
                break
        print(
            f"Retrieving PMCIDs: {len(pmcids)}/{record['Count']}",
            end='\r')
    print()

    with open("outputs/data_processing/pmcids.txt", 'w') as f:
        f.write('\n'.join(pmcids))
