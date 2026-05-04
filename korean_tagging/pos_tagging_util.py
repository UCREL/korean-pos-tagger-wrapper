import mecab_ko as MeCab


def get_mecab_tagger() -> MeCab.Tagger:
    """
    Get the MeCab Korean morphological analyser.

    Returns:
        The MeCab Korean morphological analyser.
    """
    
    return MeCab.Tagger()


def parse_mecab_output(mecab_output: str, original_string: str) -> list[tuple[str, str, bool]]:
    """
    Parse the output of the MeCab Korean morphological analyser and
    return a list of tuples containing the token, its POS tag, and whether there is a space after the token.

    To NOTE the presence of whitespace between tokens indicates that all tokens
    are between the whitespace are part of a Eojeol.

    Reference:
    https://github.com/eginhard/ko-speech-tools/blob/c34801426b39272b8d5b1f2d869397a670ff649c/src/ko_speech_tools/g2p/utils.py#L194

    Args:
        mecab_output (str): The output of the MeCab Korean morphological analyser.
        original_string (str): The original Korean string. We will remove any 
            whitespace from the start and end of this string
            (it is best this is done prior to calling this function and
            before calling the MeCab morphological analyser).

    Returns:
        list[tuple[str, str, bool]]: A list of tuples containing the token,
            its POS tag, and whether there is a space after the token
            (useful for reconstructing the original string, but do note
            this does not keep track of the amount of whitespace only the presence).
    Raises:
        ValueError: If the MeCab parsed Korean string cannot be reconstructed to it's original form.
        ValueError: If the length of space_after_token is not equal to the length of tokens_tags
            (this is a development error that should be fixed if it occurs).
    """
    original_string = original_string.strip()

    tokens_tags: list[tuple[str, str]] = []
    for line in mecab_output.split("\n"):
        if line == "EOS":
            break
        parts = line.split("\t")
        token = parts[0]
        tag = parts[1].split(",")[0]
        tag = tag.split("+")[0] # To handle the case where there are multiple POS tags per morpheme, i.e. ('인', 'VCP+ETM')
        tokens_tags.append((token, tag))

    mecab_string = "".join(token for token, _ in tokens_tags)
    original_string_without_space = original_string.replace(" ", "")
    if original_string_without_space != mecab_string:
        raise ValueError(f"The MeCab parsed Korean string:\n{mecab_string}\ncannot "
                         "be reconstructed to it's original "
                         f"form\n{original_string_without_space}\n"
                         "Please note that all strings have had whitespace removed.")
    
    space_indexes: set[int] = set()
    for character_index, character in enumerate(original_string):
        if character == " ":
            space_index = character_index
            space_indexes.add(space_index)
    
    space_after_token: list[bool] = []
    token_character_index = 0
    for token, _ in tokens_tags:
        token_char_length = len(token)
        token_character_index += token_char_length
        if token_character_index in space_indexes:
            space_after_token.append(True)
            token_character_index += 1 # required for the added space
        else:
            space_after_token.append(False)

        # To handle the case where there are multiple spaces between tokens
        # in these cases we ignore them
        while True:
            if token_character_index in space_indexes:
                token_character_index += 1
            else:
                break
            if token_character_index > len(original_string):
                break
    
    if len(space_after_token) != len(tokens_tags):
        raise ValueError(f"Length of space_after_token ({len(space_after_token)}) "
                         f"is not equal to length of tokens_tags ({len(tokens_tags)}) "
                         "THIS IS A DEVELOPMENT ERROR THAT SHOULD BE FIXED.")
    
    token_tag_space_after: list[tuple[str, str, bool]] = []
    for (token, tag), space_after in zip(tokens_tags, space_after_token):
        token_tag_space_after.append((token, tag, space_after))
    
    return token_tag_space_after