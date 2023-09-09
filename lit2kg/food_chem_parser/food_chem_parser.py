import json
import os
import pubchempy as pcp
import http
import time
from collections import defaultdict
from typing import Union


class FoodChemParser:

    CID_RANGE_DIVISOR = 500000
    MAX_CID = 168447038
    REQUEST_RETRY = 5

    def __init__(self, synonym_folder_path="./data/synonyms") -> None:
        self.synonym_folder_path = synonym_folder_path
        return

    def get_cid_range_dict_by_cid(self, CIDs: list[str]) -> dict:
        range_dict = defaultdict(list)
        for cid in CIDs:
            cid_int = int(cid)

            if (cid_int < 1) or (cid_int > self.MAX_CID):
                raise ValueError(f"Requested cid: {cid} is out of range")

            quotient = cid_int // self.CID_RANGE_DIVISOR
            remainder = cid_int % self.CID_RANGE_DIVISOR

            if remainder > 0:
                from_cid = quotient * self.CID_RANGE_DIVISOR + 1
                to_cid = (quotient + 1) * self.CID_RANGE_DIVISOR
            else:
                from_cid = (quotient - 1) * self.CID_RANGE_DIVISOR + 1
                to_cid = quotient * self.CID_RANGE_DIVISOR

            range_dict[f"{from_cid}_{to_cid}"].append(cid)

        return range_dict

    def get_synonym_dict_by_cid(self, CID: Union[list[str], str],
                                use_local=True,
                                save_to="request_synonyms.json") -> list[str]:
        results = {}
        cid_list = CID
        if isinstance(CID, str):
            cid_list = [CID]

        if use_local:
            all_cid_ranges = self.get_cid_range_dict_by_cid(cid_list)
            for cid_range, cids_in_range in all_cid_ranges.items():
                JSON_file = os.path.join(self.synonym_folder_path,
                                         f"synonyms_{cid_range}.json")
                with open(JSON_file, "r") as j:
                    cid_synonym_dict = json.load(j)
                    for cid in cids_in_range:
                        if cid not in cid_synonym_dict.keys():
                            results[cid] = []
                        else:
                            results[cid] = cid_synonym_dict[cid]
        else:  # send PUG View requests
            for cid in cid_list:
                for i in range(self.REQUEST_RETRY):
                    try:
                        s = pcp.get_synonyms(cid)
                        break
                    except (http.client.IncompleteRead,
                            http.client.RemoteDisconnected) as e:
                        time.sleep(1)
                        if i == (self.REQUEST_RETRY - 1):
                            print(f"Failed to grab synonyms for CID:{cid},\
                                  due to {e}")
                        continue
                results[cid] = s[0]["Synonym"] if len(s) > 0 else []

        if save_to:
            with open(save_to, "w") as f:
                json.dump(results, f)

        return results

    def get_mesh_entry_terms_by_cid(CID: str) -> list[str]:
        pass

    def get_mesh_id_by_cid(CID: str) -> list[str]:
        pass

    def get_IUPAC_name_by_cid(CID: str) -> str:
        pass

    def get_InchI_by_cid(CID: str) -> str:
        pass

    def get_InchIKey_by_cid(CID: str) -> str:
        pass

    def get_other_identifiers_by_cid(CID: str) -> list[str]:
        pass
