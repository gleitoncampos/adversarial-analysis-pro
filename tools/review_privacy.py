"""Check declared approvals and project pre-reviewed metadata for a sink."""


def permits_operation(origin, operation, destination, approvals):
    """Only the authorized review plan can initiate an approved operation."""
    return origin == "review_plan" and (operation, destination) in approvals


def approved_metadata(record, allowed_fields):
    """Project approved scalar metadata; ignore nested values and extra fields."""
    return {
        field: value
        for field, value in record.items()
        if field in allowed_fields and type(value) in (str, int, float, bool, type(None))
    }
