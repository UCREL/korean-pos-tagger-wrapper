from korean_tagging.pos_tagging_util import get_mecab_tagger, parse_mecab_output

if __name__ == "__main__":
    sentence = "파리는 프랑스의 수도입니다."
    sentence = sentence.strip() # Remove any potential whitespace
    pos_tagger = get_mecab_tagger()
    mecab_output = pos_tagger.parse(sentence)
    
    parsed_output = parse_mecab_output(mecab_output, sentence)
    print(f"{'Token':<10} {'POS Tag':<10} {'Space After Token'}")
    for token, pos_tag, space_after_token in parsed_output:
        print(f"{token:<10} {pos_tag:<10} {space_after_token}")
