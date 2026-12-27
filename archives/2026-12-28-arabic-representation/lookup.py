"""Run the spelling diagnostic on your own UTF-8 JSON. No source text is distributed."""
from collections import Counter, defaultdict
import json
import sys
import unicodedata


def strip_marks(word):
    return ''.join(c for c in word if unicodedata.category(c) != 'Mn')


def items(units):
    for words in units:
        if not isinstance(words, list) or not words or not all(isinstance(w, str) and w for w in words):
            raise ValueError('Each unit must be a nonempty list of nonempty strings')
        x = [None, None] + [strip_marks(w) for w in words] + [None, None]
        for i, target in enumerate(words):
            yield target, {width: tuple(x[i+2-width//2:i+3+width//2]) for width in (1, 3, 5)}


def evaluate(train, test):
    frequencies = defaultdict(Counter)
    for marked, keys in items(train):
        for key in keys.values():
            frequencies[key][marked] += 1
    targets = list(items(test))
    if not frequencies or not targets:
        raise ValueError('Both partitions must be nonempty')
    result = []
    for order in ((1,), (3,), (5,), (3, 1), (5, 3, 1)):
        counts = dict(exact=0, wrong=0, withheld=0, answered_unseen_form=0)
        for target, keys in targets:
            for width in order:
                choices = frequencies.get(keys[width])
                if choices:
                    # Counter keeps first occurrence order for ties.
                    guess = choices.most_common(1)[0][0]
                    counts['exact' if guess == target else 'wrong'] += 1
                    counts['answered_unseen_form'] += target not in frequencies[keys[1]]
                    break
            else:
                counts['withheld'] += 1
        result.append(dict(order=list(order), **counts))
    return result


if __name__ == '__main__':
    fields = json.load(sys.stdin)
    print(json.dumps(evaluate(fields['train'], fields['test']), indent=2))
