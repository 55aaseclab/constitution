"""Start the Python targets with Atheris's libFuzzer driver."""

import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import atheris


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
with atheris.instrument_imports(include=["harness", "mocks", "project_docs"]):
    from harness import Harness

from mutator import crossover, mutate


if __name__ == "__main__":
    with TemporaryDirectory(prefix="constitution-fuzz-") as directory:
        harness = Harness(Path(directory))
        if sys.argv[1:2] == ["--replay-corpus"]:
            outcomes = Counter()
            for folder in sys.argv[2:]:
                for path in sorted(Path(folder).iterdir()):
                    if path.is_file():
                        outcomes.update(harness.run(path.read_bytes()))
            for outcome, count in sorted(outcomes.items()):
                print(f"{outcome} {count}")
        else:
            raw_only = "--raw-mutation" in sys.argv
            args = [arg for arg in sys.argv if arg != "--raw-mutation"]
            options = {} if raw_only else {"custom_mutator": mutate, "custom_crossover": crossover}
            atheris.Setup(args, harness.run, **options)
            atheris.Fuzz()
