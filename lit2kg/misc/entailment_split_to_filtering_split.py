import pandas as pd

df_train = pd.read_csv('../../outputs/litsense_results/entailment_split/train_pool.tsv', sep='\t', keep_default_na=False)
df_val = pd.read_csv('../../outputs/litsense_results/entailment_split/val.tsv', sep='\t', keep_default_na=False)
df_test = pd.read_csv('../../outputs/litsense_results/entailment_split/test.tsv', sep='\t', keep_default_na=False)

df = pd.concat([df_train, df_val, df_test])
df.drop_duplicates(subset=['premise'], inplace=True)

df = df.sample(frac=1, ignore_index=True)
df = df[['hypothesis_string', 'answer', 'pmid', 'pmcid', 'premise', 'section']]
df['Label'] = ''

df_train = df.iloc[:int(len(df)*0.7)]
df_val = df.iloc[int(len(df)*0.7):int(len(df)*0.85)]
df_test = df.iloc[int(len(df)*0.85):]

df_train.to_csv('../../outputs/litsense_results/filtering_split/unannotated/train.tsv', sep='\t', index=False)
df_val.to_csv('../../outputs/litsense_results/filtering_split/unannotated/val.tsv', sep='\t', index=False)
df_test.to_csv('../../outputs/litsense_results/filtering_split/unannotated/test.tsv', sep='\t', index=False)
