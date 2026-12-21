# General utility functions


class InvalidDictKey(Exception):
    pass


def whitelisted_dict(
    whitelist: list[str],
    d: dict | None = None,
    raise_invalid: bool | None = False,
) -> dict:
    if d is None:
        d = {}
    whitelisted_d = {}
    for key, val in d.items():
        if not key in whitelist:
            if raise_invalid:
                raise InvalidDictKey(f"{key} is not a valid key")
        else:
            whitelisted_d[key] = val
    return whitelisted_d
