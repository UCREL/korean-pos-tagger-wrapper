from pathlib import Path
from typing import Annotated

import typer
from datasets import load_dataset


def main(number_sentences: Annotated[int, typer.Argument(help="Number of sentences to save to output file")],
         output_file: Annotated[Path, typer.Argument(help="Output file that contains a sentence on each new line")]) -> None:
    language_code = "ko"
    split = "train"
    dataset_id = "HuggingFaceFW/finewiki"
    wikipedia_language_dataset = load_dataset(dataset_id,
                                                language_code,
                                                split=split,
                                                streaming=True,
                                                columns=["text"])

    sentence_count = 0
    with output_file.open("w", encoding="utf-8") as f:
        for object in wikipedia_language_dataset:
            text = object["text"]
            # We skip any article that contains a table
            if "| -" in text:
                continue
            # Removes markdown headers
            text = text.replace("#", "")
            for sentence in text.split("\n"):
                sentence = sentence.strip()
                if sentence:
                    f.write(sentence + "\n")
                    sentence_count += 1
                if sentence_count >= number_sentences:
                    return


if __name__ == "__main__":
    typer.run(main)
