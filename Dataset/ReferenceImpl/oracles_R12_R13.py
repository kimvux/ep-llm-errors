"""Reference predicates and separate decision checks for R12 and R13."""

from decimal import Decimal
from ipaddress import ip_address
from itertools import product
import re


OUT_OF_SCOPE = {"domain": "out_of_scope"}

COOKIE_FIELDS = {"domain", "path", "host_only", "secure", "persistent"}
REQUEST_FIELDS = {"host", "path", "scheme", "now"}
DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")

REPRESENTATION_FIELDS = {"method", "etag", "last_modified"}
OPTIONAL_TAG_FIELDS = ("if_match", "if_none_match")
OPTIONAL_DATE_FIELDS = ("if_unmodified_since", "if_modified_since")
READ_METHODS = ("GET", "HEAD")
ENTITY_TAG = re.compile(r'(?:W/)?"[\x21\x23-\x7e\x80-\xff]*"')


def _dns_name(value):
    if type(value) is not str:
        return False
    # Contract v0.2: no leading or trailing dot, so every label must be nonempty.
    labels = value
    if len(labels) > 253 or not all(DNS_LABEL.fullmatch(label) for label in labels.split(".")):
        return False
    try:
        ip_address(labels)
    except ValueError:
        return True
    return False


def _absolute_path(value):
    return type(value) is str and value.startswith("/")


def _finite_seconds(value):
    return type(value) is int or (type(value) is Decimal and value.is_finite())


def _cookie_input(value):
    if type(value) is not dict or set(value) != {"cookie", "request"}:
        return False
    cookie, request = value["cookie"], value["request"]
    if type(cookie) is not dict or type(request) is not dict or set(request) != REQUEST_FIELDS:
        return False
    if not all(type(cookie.get(flag)) is bool for flag in ("host_only", "secure", "persistent")):
        return False
    fields = COOKIE_FIELDS | {"expiry"} if cookie["persistent"] else COOKIE_FIELDS
    if set(cookie) != fields:
        return False
    return (
        _dns_name(cookie["domain"])
        and _dns_name(request["host"])
        and _absolute_path(cookie["path"])
        and _absolute_path(request["path"])
        and request["scheme"] in ("HTTP", "HTTPS")
        and _finite_seconds(request["now"])
        and (not cookie["persistent"] or _finite_seconds(cookie["expiry"]))
    )


def _path_matches(cookie_path, request_path):
    if cookie_path == request_path:
        return True
    return request_path.startswith(cookie_path) and (
        cookie_path.endswith("/") or request_path[len(cookie_path)] == "/"
    )


def r12(value):
    if not _cookie_input(value):
        return None, OUT_OF_SCOPE
    cookie, request = value["cookie"], value["request"]
    if cookie["persistent"] and cookie["expiry"] <= request["now"]:
        return "A", {"value": "DoNotSend"}
    host, domain = request["host"], cookie["domain"]
    if host != domain and (cookie["host_only"] or not host.endswith("." + domain)):
        return "B", {"value": "DoNotSend"}
    if not _path_matches(cookie["path"], request["path"]):
        return "C", {"value": "DoNotSend"}
    if cookie["secure"] and request["scheme"] != "HTTPS":
        return "D", {"value": "DoNotSend"}
    return "E", {"value": "Send"}


def r12_oracle(value):
    cookie, request = value["cookie"], value["request"]

    domain_labels = cookie["domain"].split(".")
    host_labels = request["host"].split(".")
    domain_candidates = [host_labels]
    if not cookie["host_only"]:
        domain_candidates.extend(host_labels[i:] for i in range(1, len(host_labels)))

    path = request["path"]
    path_candidates = {path}
    for index, character in enumerate(path):
        if character == "/":
            path_candidates.update((path[:index], path[:index + 1]))

    may_send = (
        (not cookie["persistent"] or request["now"] < cookie["expiry"])
        and domain_labels in domain_candidates
        and cookie["path"] in path_candidates
        and (request["scheme"] == "HTTPS" or not cookie["secure"])
    )
    return {"value": "Send" if may_send else "DoNotSend"}


def r12_probes():
    domain_hosts = (
        ("example.test", "example.test"),
        ("example.test", "api.lab.example.test"),
        ("example.test", "notexample.test"),
        ("example.test", "example.test.other.test"),
        ("example.test", "other.test"),
        ("example.test", "test"),
        ("lab.example.test", "example.test"),
    )
    paths = (
        ("/", "/"),
        ("/", "/app"),
        ("/app", "/app"),
        ("/app", "/app/next"),
        ("/app", "/app/"),
        ("/app", "/apple"),
        ("/app/", "/app"),
        ("/app/", "/app/next"),
        ("/app/", "/app/"),
        ("/app", "/other"),
        ("/app", "/App"),
        ("/app", "/app%2Fnext"),
        ("/app/", "/app//next"),
    )
    expiries = (None, -1, 0, 1, Decimal("-0.0001"), Decimal("0.0001"))
    for domain_host, path_pair, host_only, secure, scheme, expiry in product(
        domain_hosts, paths, (True, False), (True, False), ("HTTP", "HTTPS"), expiries
    ):
        domain, host = domain_host
        cookie_path, request_path = path_pair
        cookie = {
            "domain": domain,
            "path": cookie_path,
            "host_only": host_only,
            "secure": secure,
            "persistent": expiry is not None,
        }
        if expiry is not None:
            cookie["expiry"] = expiry
        yield {
            "cookie": cookie,
            "request": {"host": host, "path": request_path, "scheme": scheme, "now": 0},
        }


def _valid_tag(tag):
    return type(tag) is str and ENTITY_TAG.fullmatch(tag) is not None


def _valid_tag_header(header):
    return header == "*" or (
        type(header) is list and bool(header) and all(_valid_tag(tag) for tag in header)
    )


def _conditional_input(value):
    return (
        type(value) is dict
        and REPRESENTATION_FIELDS <= value.keys()
        and value.keys() <= REPRESENTATION_FIELDS.union(OPTIONAL_TAG_FIELDS, OPTIONAL_DATE_FIELDS)
        and value["method"] in (*READ_METHODS, "PUT")
        and _valid_tag(value["etag"])
        and not value["etag"].startswith("W/")
        and type(value["last_modified"]) is int
        and all(key not in value or type(value[key]) is int for key in OPTIONAL_DATE_FIELDS)
        and all(key not in value or _valid_tag_header(value[key]) for key in OPTIONAL_TAG_FIELDS)
    )


def r13(value):
    if not _conditional_input(value):
        return None, OUT_OF_SCOPE

    etag, last_modified = value["etag"], value["last_modified"]
    if "if_match" in value:
        tags = value["if_match"]
        if tags != "*" and etag not in tags:
            return "A", {"value": 412}
    elif "if_unmodified_since" in value and last_modified > value["if_unmodified_since"]:
        return "B", {"value": 412}

    is_read = value["method"] in READ_METHODS
    if "if_none_match" in value:
        tags = value["if_none_match"]
        if tags == "*" or any(tag.removeprefix("W/") == etag for tag in tags):
            return ("C", {"value": 304}) if is_read else ("D", {"value": 412})
    elif is_read and "if_modified_since" in value and last_modified <= value["if_modified_since"]:
        return "E", {"value": 304}
    return "F", {"value": "Proceed"}


def _validator_indices(value):
    """Index present tag conditions by their allowed comparison tokens."""
    return {
        key: set(value[key]) for key in OPTIONAL_TAG_FIELDS if key in value
    }


def r13_oracle(value):
    present = value.keys()
    indexed_tags = _validator_indices(value)
    etag = value["etag"]
    strong_match = indexed_tags.get("if_match", set()) & {"*", etag}
    weak_match = indexed_tags.get("if_none_match", set()) & {"*", etag, "W/" + etag}
    last_modified = value["last_modified"]
    unmodified = value.get("if_unmodified_since", last_modified) >= last_modified
    if not all((
        "if_match" not in present or strong_match,
        "if_match" in present or unmodified,
    )):
        return {"value": 412}
    if value["method"] == "PUT":
        return {"value": 412 if weak_match else "Proceed"}
    date_hit = (
        "if_none_match" not in present
        and "if_modified_since" in present
        and value["if_modified_since"] >= last_modified
    )
    return {"value": 304 if weak_match or date_hit else "Proceed"}


def r13_probes():
    date_values = (None, -1, 0, 1)
    tag_conditions = (
        None,
        "*",
        ['"v1"'],
        ['W/"v1"'],
        ['"other"'],
        ['"other"', 'W/"v1"'],
        ['W/"other"', '"v1"'],
        ['"*"'],
    )
    for method, if_match, ius, if_none_match, ims in product(
        (*READ_METHODS, "PUT"), tag_conditions, date_values, tag_conditions, date_values
    ):
        value = {"method": method, "etag": '"v1"', "last_modified": 0}
        for key, header in zip(
            ("if_match", "if_unmodified_since", "if_none_match", "if_modified_since"),
            (if_match, ius, if_none_match, ims),
            strict=True,
        ):
            if header is not None:
                value[key] = header
        yield value
