from pydantic import BaseModel, Field, field_validator

from techniques import TECHNIQUES

class Guess(BaseModel):
    techniques: list[str] = Field(min_length=1, max_length=3)
    key_insight: str = Field(min_length=1)
    signals: list[str] = Field(min_length=2, max_length=3)
    
    @field_validator("techniques")
    @classmethod
    def must_be_in_list(cls, names: list[str]) -> list[str]:
        for name in names:
            if name not in TECHNIQUES:
                raise ValueError(f"not in list: {name}")

        if len(names) > 1:
            names = [name for name in names if name != "linear scan"]
        return names

class Summary(Guess):
    approach: str = Field(min_length=1)
    time: str = Field(min_length=1)
    space: str = Field(min_length=1)

if __name__ == "__main__":
    from examples import EXAMPLES

    for ex in EXAMPLES:
        Summary.model_validate(ex["summary"])
        print("ok:", ex["title"])

    bad = {**EXAMPLES[0]["summary"], "techniques": ["hashing"]}
    del bad["signals"]
    try:
        Summary.model_validate(bad)
    except ValueError as e:
        print("\nbad summary rejected:\n", e)