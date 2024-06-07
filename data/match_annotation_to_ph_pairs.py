import sys
import pandas as pd

df_lit2kgv1 = pd.read_csv('./FoodAtlas/v1/lit2kgv1.tsv',
                          sep='\t', keep_default_na=False)
# file 1
annotated_filepath = './FoodAtlas/v1/annotated/annotation_with_concentration_100_tsv.tsv'
df_annotated = pd.read_csv(annotated_filepath, sep='\t', keep_default_na=False)

rows = []
for idx, row in df_annotated.iterrows():
    sentence = row['sentence']
    df_match = df_lit2kgv1[df_lit2kgv1['premise'] == sentence]
    if df_match.shape[0] == 0:
        print(idx, row)
        print()
    row['lit2kgv1'] = '"' + \
        '\n'.join(df_match['hypothesis_string'].tolist()) + '"'
    rows.append(row)

df_new = pd.DataFrame(rows)
df_new.to_csv(
    './FoodAtlas/v1/annotated_with_concentration_lit2kgv1_added.csv', index=False)
df_new_to_query = df_new['sentence']
df_new_to_query.to_csv('./FoodAtlas/v1/to_query_with_concentration.tsv',
                       sep='\t', index=False)

# file 2
annotated_filepath = './FoodAtlas/v1/annotated/annotation_without_concentration_100.tsv'
df_annotated = pd.read_csv(annotated_filepath, sep='\t', keep_default_na=False)

rows = []
for idx, row in df_annotated.iterrows():
    sentence = row['sentence']
    df_match = df_lit2kgv1[df_lit2kgv1['premise'] == sentence]
    if df_match.shape[0] == 0:
        print(idx, row)
        print()
    row['lit2kgv1'] = '"' + \
        '\n'.join(df_match['hypothesis_string'].tolist()) + '"'
    rows.append(row)

df_new = pd.DataFrame(rows)
df_new.to_csv(
    './FoodAtlas/v1/annotated_without_concentration_lit2kgv1_added.csv', index=False)
df_new_to_query = df_new['sentence']
df_new_to_query.to_csv(
    './FoodAtlas/v1/to_query_without_concentration.tsv', sep='\t', index=False)
