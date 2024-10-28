from .._model import SentenceFilterer


if __name__ == '__main__':
    model = SentenceFilterer()

    CRITERIA = (
        "Output True if the sentence describes exactly a game, and False "
        "otherwise. For example, if the sentence describes a media adapted from a game "
        "but the media itself is not exactly a game, the output should be False."
    )

    output = model.filter(
        sentence="Final Fantasy is great.",
        criteria="Output True if the sentence describes exactly a game, and False otherwise. For example, if the sentence describes a media adapted from a game but the media itself is not exactly a game, the output should be False."
    )
    print(
        "Test 1: Sentence: 'Final Fantasy is great.'\n"
        "Expected: True\n"
        f"Output: {output}\n"
    )

    output = model.filter(
        sentence="The Lord of the Rings is a trilogy of epic fantasy adventure films directed by Peter Jackson.",
        criteria="The sentence is about a game."
    )
    print(
        "Test 2: Sentence: 'The Lord of the Rings is a trilogy of epic fantasy adventure films directed by Peter Jackson.'\n"
        "Expected: False\n"
        f"Output: {output}\n"
    )

    output = model.filter(
        sentence="Final Fantasy VII: Advent Children is a 2005 Japanese adult animated science fantasy action-adventure film directed by Tetsuya Nomura, written by Kazushige Nojima, and produced by Yoshinori Kitase and Shinji Hashimoto.",
        criteria="The sentence is about a game."
    )
    print(
        "Test 3: Sentence: 'Final Fantasy VII: Advent Children is a 2005 Japanese adult animated science fantasy action-adventure film directed by Tetsuya Nomura, written by Kazushige Nojima, and produced by Yoshinori Kitase and Shinji Hashimoto.'\n"
        "Expected: False\n"
        f"Output: {output}\n"
    )

    output = model.filter(
        sentence="The Lord of the Rings: Gollum is developed by Daedalic Entertainment. It is set in the fictional world of Middle-earth created by J. R. R. Tolkien, takes place in between the events of The Hobbit and The Fellowship of the Ring.",
        criteria="The sentence is about a game."
    )
    print(
        "Test 4: Sentence: 'The Lord of the Rings: Gollum is developed by Daedalic Entertainment. It is set in the fictional world of Middle-earth created by J. R. R. Tolkien, takes place in between the events of The Hobbit and The Fellowship of the Ring.'\n"
        "Expected: True\n"
        f"Output: {output}\n"
    )