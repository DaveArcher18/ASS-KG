
import json
from jsonschema import validate

def main():
    with open("schema.json", "r") as f:
        schema = json.load(f)

    with open("S0.json", "r") as f:
        instance = json.load(f)

    validate(instance=instance, schema=schema)
    print("Validation successful!")

if __name__ == "__main__":
    main()
