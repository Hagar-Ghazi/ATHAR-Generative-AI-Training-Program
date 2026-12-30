import pytest
from jsonschema import Draft202012Validator, ValidationError, validate

from schemas import SCHEMAS


def test_schemas_are_valid():
    for schema in SCHEMAS.values():
        Draft202012Validator.check_schema(schema)


@pytest.mark.parametrize("name,args", [
    ("lookup_profile", {}), ("lookup_profile", {"field": 3}),
    ("request_notification", {"message": "   "}),
    ("request_notification", {"message": "x" * 201}),
    ("request_notification", {"message": "hi", "topic": "x"}),
])
def test_bad_arguments(name, args):
    with pytest.raises(ValidationError):
        validate(args, SCHEMAS[name])
