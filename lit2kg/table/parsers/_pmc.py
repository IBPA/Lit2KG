from typing import Any

import pandas as pd
from bs4 import BeautifulSoup
import bs4

from ...utils import PMCArticleLoader


class PMCTableParser:
    """A class of parser for PMC tables.

    Args:
        path_data (str): The path to the PMC dataset.

    """

    def __init__(
            self,
            path_data: str = "/data/lfz/projects/Lit2KG/data/PMC",
            ):
        self.path_data = path_data

        self._article_loader = PMCArticleLoader()

    def _append_table(
            self,
            table_rows: list[list],
            x: int,
            y: int,
            value: Any,
            ) -> bool:
        """Append the value to the table given row and column indices.

        Args:
            table_rows (list): The table in list format.
            x (int): The row index.
            y (int): The column index.
            value (Any): The value to be appended.

        Returns:
            bool: Whether the value is appended successfully.

        """
        # If the indices are out of the range, extend the table.
        while x >= len(table_rows):
            table_rows += [[]]
        while y >= len(table_rows[x]):
            table_rows[x] += [None]

        # If the cell is empty, append the value. Otherwise, there is an
        #   alignment error.
        if table_rows[x][y] is None:
            table_rows[x][y] = value
            return True
        else:
            return False

    def _transform_table_xml_to_df(
            self,
            table: bs4.element.Tag,
            ) -> pd.DataFrame:
        """Transform the table in XML format to DataFrame.

        Args:
            table (bs4.element.Tag): The table in XML format.

        Returns:
            pd.DataFrame or None: The table in DataFrame format. If the table
                is not well-formated, return None.

        """
        thead = table.find_all('thead')
        tbody = table.find_all('tbody')

        # Otherwise, there is some edge case.
        assert len(thead) <= 1 and len(tbody) == 1

        trs = []
        if len(thead) == 1:
            trs += thead[0].find_all('tr')
        trs += tbody[0].find_all('tr')

        table_rows = []
        for i, tr in enumerate(trs):
            j = 0
            for td in tr.find_all('td'):
                cs = int(td.attrs['colspan']) if 'colspan' in td.attrs else 1
                rs = int(td.attrs['rowspan']) if 'rowspan' in td.attrs else 1

                for ll in range(rs):
                    for k in range(cs):
                        if self._append_table(
                                table_rows, i + ll, j + k, td.text
                                ):
                            continue
                        else:
                            raise ValueError(
                                "Something wrong with my code to align the "
                                "table content."
                            )
                j += cs

        try:
            table = pd.DataFrame(table_rows)
        except Exception:
            table = None

        return table

    def get_available_pmcids(self):
        """Get the list of available PMC IDs.

        Returns:
            list[str]: The list of available PMC IDs.

        """
        return self._article_loader.get_available_pmcids()

    def parse(
            self,
            pmcid: str,
            ) -> list[dict]:
        """Parse the tables in the article.

        Args:
            pmcid (str): The PMCID starts with 'PMC'.

        Returns:
            list[dict]: The list of tables in the article. Each table is a
                stored in a form of dictionary, which contains the metadata
                and the content of the table.

        """
        article_xml = self._article_loader.get_article(pmcid)

        soup = BeautifulSoup(article_xml, 'lxml')
        results = []

        table_wraps = soup.find_all('table-wrap')
        for i, table_wrap in enumerate(table_wraps):
            result = {
                'metadata': {
                    'pmcid': pmcid,
                    'table_index': i,
                },
                'content': None,
            }

            title = table_wrap.find_all('label', recursive=False)
            caption = table_wrap.find_all('caption', recursive=False)
            footer = table_wrap.find_all('table-wrap-foot', recursive=False)
            table = table_wrap.find_all('table')

            # Otherwise, there is some edge case.
            assert len(title) <= 1

            if len(caption) != 1 or len(footer) > 1 or len(table) != 1:
                result['metadata']['title'] = None
                result['metadata']['caption'] = None
                result['metadata']['footer'] = None
                result['metadata']['extracted'] = False
                result['metadata']['reason'] \
                    = 'Not exactly one caption, footer, and table.'
            else:
                table = self._transform_table_xml_to_df(table[0])
                if table is None:
                    result['metadata']['title'] = None
                    result['metadata']['caption'] = None
                    result['metadata']['footer'] = None
                    result['metadata']['extracted'] = False
                    result['metadata']['reason'] \
                        = 'Table is not well-formated.'
                else:
                    result['metadata']['title'] \
                        = title[0].text if len(title) == 1 else None
                    result['metadata']['caption'] = caption[0].text
                    result['metadata']['footer'] \
                        = footer[0].text if len(footer) == 1 else None
                    result['metadata']['extracted'] = True
                    result['metadata']['reason'] = None
                    result['content'] = table
            results += [result]

        return results
