from ._model import SentenceFilterer


if __name__ == '__main__':
    model = SentenceFilterer()

    output = model.filter(
        sentence="Final Fantasy is great.",
        criteria="The sentence is about a game."
    )
    print(output)
