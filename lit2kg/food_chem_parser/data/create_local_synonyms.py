import json
import os
import argparse
from tqdm import tqdm
from collections import defaultdict

SAVE_TO = "./synonyms"
MAX_CID = 168447038
CID_RANGE_DIVISOR = 500000


def parse_argument() -> argparse.Namespace:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--save_to",
        type=str,
        default=SAVE_TO,
        help="Directory to save files for synonyms",
    )

    args = parser.parse_args()
    return args


def save_synonym_dict_to_JSON(synonym_dict, save_to, from_cid, to_cid):
    json_path = os.path.join(save_to, f"synonyms_{from_cid}_{to_cid}.json")
    with open(json_path, "w") as f:
        json.dump(synonym_dict, f)
    return


def create_synonym_files(save_to):
    files_num = MAX_CID//CID_RANGE_DIVISOR
    print(f"Creating {files_num} files in total to path: {save_to}")
    progress_bar = tqdm(total=files_num)
    synonym_dict = defaultdict(list)

    # First round starts from cids 1 to 500,000.
    from_cid = 1
    to_cid = CID_RANGE_DIVISOR
    progress_bar.set_description(
        f"Gathering synonyms for cid {from_cid} - {to_cid}")

    with open("CID-Synonym-filtered", "r") as f:
        line = f.readline()
        while line:
            cid, synonym = line.split("\t")
            cid = int(cid)
            if cid > to_cid:  # not all compounds have synonyms
                save_synonym_dict_to_JSON(dict(synonym_dict),
                                          save_to,
                                          from_cid,
                                          to_cid)
                # next 500,000 compounds
                from_cid = to_cid + 1
                to_cid = to_cid + CID_RANGE_DIVISOR
                progress_bar.update(1)
                progress_bar.set_description(
                    f"Gathering synonyms for cid {from_cid} - {to_cid}")
                synonym_dict = defaultdict(list)
            synonym_dict[cid].append(synonym.strip())
            line = f.readline()

        # last round
        save_synonym_dict_to_JSON(dict(synonym_dict),
                                  save_to,
                                  to_cid+1,
                                  MAX_CID)
        progress_bar.update(1)
    return


def main():
    args = parse_argument()
    if not os.path.exists(args.save_to):
        raise ValueError("Specified save_to path does not exist.")
    create_synonym_files(args.save_to)


if __name__ == "__main__":
    main()
