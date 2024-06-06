import json
import os
import pubchempy as pcp
import http
import time
import glob
from collections import defaultdict
from typing import Union
from typing import List


class FoodChemParser:

    CID_RANGE_DIVISOR = 500000
    REQUEST_RETRY = 5

    def __init__(self, saved_synonym_folder_path="./outputs/synonyms") -> None:
        self.saved_synonym_folder_path = saved_synonym_folder_path
        self.local_max_cid = self.get_local_max_cid()
        return

    def get_local_max_cid(self):
        all_synonym_files = glob.glob(
            os.path.join(self.saved_synonym_folder_path, "*.json"))

        if len(all_synonym_files) == 0:
            raise FileNotFoundError(
                "No synonym files, please create them first.")

        cid_upper_limits = [int(file_name.removesuffix(".json").split("_")[-1])
                            for file_name in all_synonym_files]

        return max(cid_upper_limits)

    def get_cid_range_dict_by_cid(self, CIDs: List[str]) -> dict:
        range_dict = defaultdict(list)
        for cid in CIDs:
            cid_int = int(cid)

            if cid_int < 1:
                raise ValueError(f"CID: {cid} is invalid, should be > 0")

            quotient = cid_int // self.CID_RANGE_DIVISOR
            remainder = cid_int % self.CID_RANGE_DIVISOR

            if remainder > 0:
                from_cid = quotient * self.CID_RANGE_DIVISOR + 1
                to_cid = (quotient + 1) * self.CID_RANGE_DIVISOR
            else:
                from_cid = (quotient - 1) * self.CID_RANGE_DIVISOR + 1
                to_cid = quotient * self.CID_RANGE_DIVISOR

            # avoid being out of searchable range
            to_cid = min(to_cid, self.local_max_cid)
            range_dict[f"{from_cid}_{to_cid}"].append(cid)

        return range_dict

    def get_synonym_dict_by_cid(self, CID: Union[List[str], str],
                                use_local=True,
                                save_to="./outputs/request_synonyms.json"
                                ) -> List[str]:
        results = {}
        searchable_cids = []
        cid_list = CID
        if isinstance(CID, str):
            cid_list = [CID]

        for cid in cid_list:
            if int(cid) <= self.local_max_cid and int(cid) > 0:
                searchable_cids.append(cid)
            else:
                results[cid] = []

        if use_local:
            all_cid_ranges = self.get_cid_range_dict_by_cid(searchable_cids)
            for cid_range, cids_in_range in all_cid_ranges.items():
                JSON_file = os.path.join(self.saved_synonym_folder_path,
                                         f"synonyms_{cid_range}.json")
                with open(JSON_file, "r") as j:
                    cid_synonym_dict = json.load(j)
                    for cid in cids_in_range:
                        if cid not in cid_synonym_dict.keys():
                            results[cid] = []
                        else:
                            results[cid] = cid_synonym_dict[cid]
        else:  # send PUG View requests
            for cid in searchable_cids:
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

    def get_mesh_entry_terms_by_cid(CID: str) -> List[str]:
        pass

    def get_mesh_id_by_cid(CID: str) -> List[str]:
        pass

    def get_IUPAC_name_by_cid(CID: str) -> str:
        pass

    def get_InchI_by_cid(CID: str) -> str:
        pass

    def get_InchIKey_by_cid(CID: str) -> str:
        pass

    def get_other_identifiers_by_cid(CID: str) -> List[str]:
        pass
