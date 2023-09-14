## How to Use

To prepare local CID and Synonyms .json files:

    First, we need to download all CIDs and Synonyms information, please run the "data/download_CID_Synonym_filtered.sh":
        sh download_CID_Synonym_filtered.sh

    Second, run "data_processing/create_local_synonyms.py", and all .json files will be stored in "outputs/synonyms":
        python create_local_synonyms.py

Start using the food_chem_parser:

    import food_chem_parser as fcp
    parser = fcp.FoodChemParser()

    # We can get the max CID from the local files
    parser.local_max_cid

    # Request synonyms for a CID or a list of CIDs, use local files by default, return empty list if can't find synonyms for a CID.
    parser.get_synonym_dict_by_cid("1")
    parser.get_synonym_dict_by_cid(["1", "2", "3"])

    # Request by using PUG view requests to PubChem
    parser.get_synonym_dict_by_cid(["1","2","3"], use_local = False)

    # To specify where to save result dicitonary, default = "./outputs/request_synonyms.json"
    parser.get_synonym_dict_by_cid(["1", "2", "3"], save_to = "(path to save)")
