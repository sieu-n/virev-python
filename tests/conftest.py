import generate

# git ignores src/virev/_generated.py, so each test run writes it from openapi.json before a test imports virev.
generate.main(["--from-snapshot"])
