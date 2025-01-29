from ast import literal_eval
from itertools import product
import shlex
import subprocess
import sys

import pandas as pd
from tqdm import tqdm


def flatten(L):
    for item in L:
        try:
            yield from flatten(item)
        except TypeError:
            yield item


def parenthetic_contents(string):
    """Generate parenthesized contents in string as pairs (level, contents)."""
    stack = []
    for i, c in enumerate(string):
        if c == '(':
            stack.append(i)
        elif c == ')' and stack:
            start = stack.pop()
            yield [len(stack), string[start + 1: i]]


def helper(s):
    ans = []

    idx = 0
    while idx < len(s):
        if s[idx] == '(':
            inside_parentheses = ''
            idx += 1
            while idx < len(s) and s[idx] != ')':
                inside_parentheses += s[idx]
                idx += 1

            inside_parentheses = shlex.split(inside_parentheses)
            if 'AND' in inside_parentheses and 'OR' in inside_parentheses:
                raise RuntimeError()
            elif 'AND' in inside_parentheses:
                inside_parentheses = ' '.join(
                    [x for x in inside_parentheses if x != 'AND'])
            elif 'OR' in inside_parentheses:
                inside_parentheses = [
                    x for x in inside_parentheses if x != 'OR']

            ans.append(inside_parentheses)
        else:
            substr = ''
            while idx+1 < len(s) and s[idx+1] != '(':
                substr += s[idx]
                idx += 1

            if idx == len(s)-1:
                substr += s[-1]

            substr = shlex.split(substr)
            ans.extend(substr)

        idx += 1

    while 'AND' in ans:
        if 'AND' in ans:
            and_index = ans.index('AND')

            if isinstance(ans[and_index-1], str):
                left = [ans[and_index-1]]
            else:
                left = ans[and_index-1]

            if isinstance(ans[and_index+1], str):
                right = [ans[and_index+1]]
            else:
                right = ans[and_index+1]

            temp = [' '.join(x) for x in product(left, right)]
            ans = ans[:and_index-1] + [temp] + ans[and_index+2:]

    final_ans = []
    for x in ans:
        if isinstance(x, list):
            final_ans.extend(x)
        elif x == 'OR':
            continue
        else:
            final_ans.append(x)

    return final_ans


def remove_square_bracket(s):
    ans = ''
    idx = 0
    while idx < len(s):
        if s[idx] == '[':
            while s[idx] != ']':
                idx += 1
        else:
            ans += s[idx]

        idx += 1

    ans.replace(' AND ', ' & ')

    return ans


def solver(s):
    ans = shlex.split(s)

    if 'AND' in ans and 'OR' in ans:
        raise RuntimeError()
    elif 'AND' in ans:
        ans = ' '.join([x for x in ans if x != 'AND'])
        ans = f'"{ans}"'
    elif 'OR' in ans:
        ans = s

    return ans


def new_helper(s):
    result = list(parenthetic_contents(s))
    if not result:
        return s

    result.sort(key=lambda x: x[0], reverse=True)
    max_levels = max([x[0] for x in result])
    assert max_levels <= 1

    for depth, substr in result:
        if depth != 1:
            continue

        replace_from = f'({substr})'
        replace_to = solver(substr)
        s = s.replace(replace_from, replace_to)

    return s


df = pd.read_csv('./FoodAtlas/food_terms_new.txt',
                 sep='\t', keep_default_na=False)
queries = sorted(set(df['query'].tolist()))
email = input('Enter your Entrez email: ')
translated_data = []
for query in tqdm(queries):
    raw_translation = []
    translation = []
    for db in ['pubmed', 'pmc']:
        print(f"Query: {query}")
        popen_args = ('esearch', '-db', db, '-translate',
                      '-query', query, '-email', email)
        result = subprocess.check_output(popen_args).decode('utf-8')[:-1]
        print(f"Result: {result}")
        raw_translation.append(result)
        result = remove_square_bracket(result)
        print(f"Removed square bracket: {result}")
        result = new_helper(result)
        print(f"New helper: {result}")
        result = helper(result)
        print(f"Helper: {result}")
        translation.extend(result)

    translation = sorted(set(translation))
    print(f"Translation: {translation}")
    print()

    translated_data.append([query, raw_translation, translation])

df_translated = pd.DataFrame(translated_data, columns=[
                             'query', 'raw_translation', 'translation'])
df_translated.to_csv(
    './FoodAtlas/translated_food_terms_new.txt', sep='\t', index=False)

df_translated = pd.read_csv(
    './FoodAtlas/translated_food_terms_new.txt', sep='\t', keep_default_na=False)
df_translated['translation'] = df_translated['translation'].apply(literal_eval)
all_foods = set([y for x in df_translated['translation'].tolist() for y in x])

with open('./FoodAtlas/all_foods_new.txt', 'w') as f:
    for food in all_foods:
        f.write(f'{food}\n')
