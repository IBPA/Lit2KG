import pickle


class PMCArticleLoader:
    """A class of loader for PMC articles.

    Args:
        path_pmc2path (str): The path to the pickle file which is a hash table
            from PMC ID to file path.

    Attributes:
        _pmc2path (dict): The hash table from PMC ID to file path.

    """

    def __init__(
            self,
            path_pmc2path: str = "data/PMC/pmc2path.pkl",
            ):
        self.path_pmc2path = path_pmc2path

        self._load_pmc2path()

    def _load_pmc2path(self):
        with open(self.path_pmc2path, 'rb') as f:
            self._pmc2path = pickle.load(f)

    def get_available_pmcids(self):
        return list(self._pmc2path.keys())

    def get_article(self, pmcid: str, skip_error: bool = True):
        try:
            path = self._pmc2path[pmcid]
            with open(path, 'r') as f:
                article = f.read()

        except KeyError:
            if skip_error:
                article = None
            else:
                raise KeyError(
                    f"PMCID {pmcid} not found in the Open Access subset."
                )

        return article
