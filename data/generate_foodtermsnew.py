# read entities file
import pandas as pd

entities = pd.read_csv('./FoodAtlas/v3.2_20250121/entities.tsv', sep='\t')
# filter out the food entities
food_entities = entities[entities['entity_type'] == 'food']
print(food_entities.head())
# change common_name to query
food_entities = food_entities.rename(columns={'common_name': 'query'})
# remove parenthesis
food_entities['query'] = food_entities['query'].str.replace(
    r'\(.*\)', '', regex=True)
# remove quotes
food_entities['query'] = food_entities['query'].str.replace(
    r'\"', '', regex=True)
# remove single quotes
food_entities['query'] = food_entities['query'].str.replace(
    r'\'', '', regex=True)
# write query to file
food_entities['query'].to_csv(
    './FoodAtlas/food_terms_new.txt', index=False, header=True, sep='\t')
