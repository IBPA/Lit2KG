#!/bin/bash

# Download CID Synonyms from PubChem
wget https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/CID-Synonym-filtered.gz
gzip -d CID-Synonym-filtered.gz
mkdir -p ../outputs/synonyms