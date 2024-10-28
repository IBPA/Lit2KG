import os
import pickle
from tqdm import tqdm


def get_pmcid2path():
    """
    """
    if os.path.exists("outputs/cache/pmcid2path.pkl"):
        with open("outputs/cache/pmcid2path.pkl", 'rb') as f:
            pmcid2path = pickle.load(f)
        return pmcid2path

    os.makedirs("outputs/cache", exist_ok=True)
    PATH_PMC = "/mnt/data/shared/PMC"

    pmcid2path = {}
    for dirname in ['oa_comm', 'oa_noncomm', 'oa_other']:
        path = f"{PATH_PMC}/{dirname}"
        for pmc_dir in os.listdir(path):
            if not pmc_dir.startswith('PMC'):
                continue
            path_ = f"{path}/{pmc_dir}"
            for art in tqdm(os.listdir(path_)):
                pmcid2path[art] = f"{path_}/{art}"

    with open("outputs/cache/pmcid2path.pkl", 'wb') as f:
        pickle.dump(pmcid2path, f)

    return pmcid2path


if __name__ == '__main__':
    pmcid2path = get_pmcid2path()

    # Retrieve all apple-related documents.
    keywords_food = ['apple', 'apples']
    keywords_composition = ['chemical', 'nutrient', 'metabolite', 'composition']
    docs = []
    for pmcid, path in tqdm(pmcid2path.items(), total=len(pmcid2path)):
        text = None
        with open(path, 'r') as f:
            text = f.read()

        if any(kw in text for kw in keywords_food) \
                and any(kw in text for kw in keywords_composition):
            docs.append((pmcid, text))

    print(len(docs))