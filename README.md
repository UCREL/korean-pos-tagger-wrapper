# Korean Tagging

## Korean POS Tagging

The Korean POS tagger we have chosen is the [MeCab-ko](https://bitbucket.org/eunjeon/mecab-ko/src/master/) whereby we have used the Python binding [pymecab-ko](https://github.com/NoUnique/pymecab-ko) as our Korean morphological analyser. The analyser does not always split multiple morphemes but rather keeps them as one surface form, when this happens each individual's morpheme POS tag is combined and represented in the surface form's POS tag sequence, i.e. `즐거운` can have the POS tag sequence `VA+ETM` whereby the combination of POS tags is represented through the `+` symbol. The POS tag generated are from the [Sejong POS tagset of which there are 45 POS tags in the core tagset.](https://aclanthology.org/2020.lrec-1.472.pdf)

When the combination of POS tags occur we take the first tag as the POS tag representing the morpheme as this typically contains the base meaning.

The challenges with the MeCab-ko tagger:
* Does not inform us when and where spacing is performed to create an `Eojeol` therefore we cannot recreate the original text string. **However**, we can post process this ourselves as the analyser is not character destructive and we know the only character missing is whitespace. **We have now implemented this as we provide information on when a token has a space after it or not.**
* Can produce more than one POS tag per morpheme which currently [PyMUSAS (Word Sense Disambiguation library)](https://github.com/UCREL/pymusas) cannot handle as it expect one POS tag per morpheme, but in the future PyMUSAS could. 


Sejong POS tagset taken from ["Preparing Korean Data for the Shared Task on Parsing Morphologically Rich Languages"](https://arxiv.org/abs/1309.1649)

![Table containing the Sejong POS tagset whereby each POS tag is listed with a English description of the tag.](./images/sejong_tagset.png)

Mapping from Sejong POS tagset to UPOS tagset taken from ["An Enhanced Mapping Scheme of the Universal Part-Of-Speech for Korean"](https://aclanthology.org/2020.lrec-1.472.pdf)

![Table containing a mapping of Sejong POS tags to UPOS tags.](./images/sejong_pos_to_upos.png)

### Python requirements

Supports Python versions `3.10-3.13`.

``` bash
pip install mecab-ko
```

### POS Tagging Example

The utility functions used in the code below can be found in [./korean_tagging/pos_tagging_util.py](./korean_tagging/pos_tagging_util.py)

``` python
from korean_tagging.pos_tagging_util import get_mecab_tagger, parse_mecab_output

sentence = "파리는 프랑스의 수도입니다."
sentence = sentence.strip() # Remove any potential whitespace
pos_tagger = get_mecab_tagger()
mecab_output = pos_tagger.parse(sentence)

parsed_output = parse_mecab_output(mecab_output, sentence)
print(f"{'Token':<10} {'POS Tag':<10} {'Space After Token'}")
for token, pos_tag, space_after_token in parsed_output:
    print(f"{token:<10} {pos_tag:<10} {space_after_token}")
```

Outputs:

``` bash
Token      POS Tag    Space After Token
파리         NNP        False
는          JX         True
프랑스        NNP        False
의          JKG        True
수도         NNG        False
입니다        VCP        False
.          SF         False
```

As you can see it has split the sentence `파리는 프랑스의 수도입니다.` into its morphemes and assigned a Part Of Speech (POS) tag as well as denoting if there is a space after the morpheme which can be useful to reconstruct the Eojeol.


### Development Setup

If you want to develop on this codebase follow this setup guide:

You can either use the dev container with your favourite editor, e.g. VSCode. Or you can create your setup locally below we demonstrate both.

In both cases they share the same tools, of which these tools are:
* [uv](https://docs.astral.sh/uv/) for Python packaging and development
* [make](https://www.gnu.org/software/make/) (OPTIONAL) for automation of tasks, not strictly required but makes life easier.

#### Dev Container

A [dev container](https://containers.dev/) uses a docker container to create the required development environment, the Dockerfile we use for this dev container can be found at [./.devcontainer/Dockerfile](./.devcontainer/Dockerfile). To run it locally it requires docker to be installed, you can also run it in a cloud based code editor, for a list of supported editors/cloud editors see [the following webpage.](https://containers.dev/supporting)

To run for the first time on a local VSCode editor (a slightly more detailed and better guide on the [VSCode website](https://code.visualstudio.com/docs/devcontainers/tutorial)):
1. Ensure docker is running.
2. Ensure the VSCode [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension is installed in your VSCode editor.
3. Open the command pallete `CMD + SHIFT + P` and then select `Dev Containers: Rebuild and Reopen in Container`

You should now have everything you need to develop, `uv`, `make`, for VSCode various extensions like `Pylance`, etc.

If you have any trouble see the [VSCode website.](https://code.visualstudio.com/docs/devcontainers/tutorial).

#### Local

To run locally first ensure you have the following tools installed locally:
* [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python packaging and development. (version `0.9.9`)
* [make](https://www.gnu.org/software/make/) (OPTIONAL) for automation of tasks, not strictly required but makes life easier.
  * Ubuntu: `apt-get install make`
  * Mac: [Xcode command line tools](https://mac.install.guide/commandlinetools/4) includes `make` else you can use [brew.](https://formulae.brew.sh/formula/make)
  * Windows: Various solutions proposed in this [blog post](https://earthly.dev/blog/makefiles-on-windows/) on how to install on Windows, including `Cygwin`, and `Windows Subsystem for Linux`.

When developing on the project you will want to install the Python package locally in editable format with all the extra requirements, this can be done like so:

```bash
uv sync
```

### Running linters and tests

Linting and formatting with [ruff](https://docs.astral.sh/ruff/) it is a replacement for tools like Flake8, isort, Black etc, and we us [ty](https://github.com/astral-sh/ty) for type checking.

To run the linting:

``` bash
make lint
```

### Testing

To run the tests (uses pytest and coverage) and generate a coverage report:

``` bash
make test
```

We got the Korean Wikipedia data that is stored in [./tests/data/ko_wikipedia.txt](./tests/data/ko_wikipedia.txt), that is used to test for the POS tagger on a 10,000 line text corpus to ensure it works on a larger scale without error, by running the following which downloads Wikipedia data from the [HuggingFaceFW/finewiki dataset](https://huggingface.co/datasets/HuggingFaceFW/finewiki).
``` bash
uv run ./tests/get_wikipedia_data.py 10000 ./data/ko_wikipedia.txt
```