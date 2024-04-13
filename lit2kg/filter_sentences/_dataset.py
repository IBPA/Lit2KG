# -*- coding: utf-8 -*-
"""Dataset methods for sentence filtering.

Tokenization -> lower casing -> stop words removal -> lemmatization

Authors:
    Fangzhou Li - fzli@ucdavis.edu
    Jason Youn - jyoun@ucdavis.edu

Todo:
    * TODOs

"""
import sys
from typing import List

import torch
from torch.utils.data import Dataset, DataLoader
from torch.nn.utils.rnn import pad_sequence
from tqdm import tqdm
from transformers import PreTrainedTokenizerBase
import pandas as pd


class Lit2KGSentenceFilteringDataset(Dataset):
    """Sentence filtering dataset.
    Reference: https://www.kaggle.com/code/tks0123456789/nli-by-bert-pytorch.

    Args:
        sentences: list of sentences
        labels: list of labels
        tokenizer: tokenizer
        max_seq_len: maximum sequence length

    """

    def __init__(
            self,
            sentences: List[str],
            tokenizer: PreTrainedTokenizerBase,
            labels: List[int] = None,
            label_mapper: dict = {
                '1': 1, '0': 0
            },
            max_seq_len: int = 512):
        if labels is not None:
            self.labels = torch.LongTensor(
                [label_mapper[label] if label_mapper else label for label in labels]
            )
        else:
            self.labels = None

        self.max_tokens = 0
        self.inputs = []
        print('Building dataset...')
        for s in tqdm(sentences):
            s_ids = tokenizer.encode(s, add_special_tokens=False)
            while len(s_ids) > max_seq_len - 2:
                s_ids.pop()

            input_ids = [tokenizer.cls_token_id] + s_ids + [tokenizer.sep_token_id]
            attention_mask = [1] * len(input_ids)
            token_type_ids = [0] * len(input_ids)

            self.inputs.append([
                torch.LongTensor(input_ids),
                torch.IntTensor(attention_mask),
                torch.IntTensor(token_type_ids)
            ])
            self.max_tokens = max(self.max_tokens, len(input_ids))

        print("Longest Sequence Length:", self.max_tokens)

    def __len__(self):
        return len(self.inputs)

    def __getitem__(self, idx):
        if self.labels is not None:
            return self.inputs[idx], self.labels[idx]
        else:
            return self.inputs[idx], None


def collate_fn_padding(batch):
    """Collate function for padding.

    Args:
        batch: A list of samples.

    Returns:
        A tuple of (inputs, labels). Inputs are tuples of the following:
            input_ids: A tensor of shape (batch_size, seq_len)
            attention_mask: A tensor of shape (batch_size, seq_len)
            token_type_ids: A tensor of shape (batch_size, seq_len)

    """
    inputs, labels = list(zip(*batch))

    input_ids_batch, attention_mask_batch, token_type_ids_batch = zip(*inputs)
    input_ids_batch = pad_sequence(
        input_ids_batch, batch_first=True, padding_value=0)
    attention_mask_batch = pad_sequence(
        attention_mask_batch, batch_first=True, padding_value=0)
    token_type_ids_batch = pad_sequence(
        token_type_ids_batch, batch_first=True, padding_value=0)

    if labels[0] is None:
        return (input_ids_batch, attention_mask_batch, token_type_ids_batch), \
            None
    else:
        return (input_ids_batch, attention_mask_batch, token_type_ids_batch), \
            torch.stack(labels, dim=0)


def get_lit2kg_data_loader(
        path_data: str,
        tokenizer: PreTrainedTokenizerBase,
        train: bool = True,
        max_seq_len: int = 512,
        batch_size: int = 1,
        shuffle: bool = True,
        num_workers: int = 0,
        collate_fn: callable = collate_fn_padding,
        verbose: bool = True):
    """Get data loader for lit2kg sentence filtering dataset.

    Args:
        path_data: path to the data
        tokenizer: tokenizer
        train: whether the dataset is used to training. if false, the dataset
            will not contain labels
        max_seq_len: maximum sequence length
        batch_size: batch size
        shuffle: whether to shuffle the data
        num_workers: number of workers
        collate_fn: collate function
        verbose: whether to print out the information

    Returns:
        data loaders for training and testing

    """
    data = pd.read_csv(path_data, sep='\t', keep_default_na=False)
    if train:
        data = data[['sentence', 'Label']]
    else:
        data = data[['sentence']]

    if verbose:
        print()
        print(f'Number of samples: {data.shape[0]}')
        print()
        if train:
            print(data['Label'].value_counts())
            print()

    dataset = Lit2KGSentenceFilteringDataset(
        sentences=data['sentence'].tolist(),
        tokenizer=tokenizer,
        labels=data['Label'].tolist() if train else None,
        label_mapper=None,
        max_seq_len=max_seq_len,
    )

    data_loader = DataLoader(
        dataset=dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=num_workers,
        collate_fn=collate_fn,
    )

    return data_loader
