# read entities file
import pandas as pd

entities = pd.read_csv('./FoodAtlas/v3.2_20250121/entities.tsv', sep='\t')
# filter out the disease entities
disease_entities = entities[entities['entity_type'] == 'disease']
print(disease_entities.head())
# change common_name to query
disease_entities = disease_entities.rename(columns={'common_name': 'query'})
# write query to file
disease_entities['query'].to_csv(
    './FoodAtlas/disease_terms.txt', index=False, header=True, sep='\t')
