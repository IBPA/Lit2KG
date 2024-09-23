1. Obtain the API key

We utilize the Entrez Programming Utilities (E-utilities) to query NCBI database. By including the API key with the request, we can get a higher rate of 10 requests per second instead of the 3 requests per second. Follow the instructions in the document (https://www.ncbi.nlm.nih.gov/books/NBK25497/) under the section 'API Keys' to 1) create an account and 2) obtain API key from the Settings page of their NCBI account (https://account.ncbi.nlm.nih.gov/settings/).

2. Install E-utilities for the Unix command line.

Run the following command to install the E-utilities.

sh -c "$(wget -q https://ftp.ncbi.nlm.nih.gov/entrez/entrezdirect/install-edirect.sh -O -)"

Reference: https://www.ncbi.nlm.nih.gov/books/NBK179288/

3. Set the API key as an environment variable. Consider putting it in your .bash_profile for reusability.

export NCBI_API_KEY=unique_api_key

4. Run code

python search_pubmed_pmc.py --query=../../data/FoodAtlas/food_terms.txt

Make sure to use --query_type=food_chem or --query_type=food_disease
