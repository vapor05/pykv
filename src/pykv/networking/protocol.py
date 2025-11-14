from dataclasses import dataclass
import enum
import json

from pykv.exceptions import PyKvException


class ProtocolException(PyKvException):
    pass


@dataclass(slots=True, frozen=True)
class ProtoHeader:
    header_length: int


def parse_protoheader(data: bytes) -> ProtoHeader:
    if len(data) < 2:
        raise ProtocolException("invalid request, contains invalid proto header")

    return ProtoHeader(int.from_bytes(data[:2], byteorder="big"))


class ByteOrder(enum.StrEnum):
    BIG = "big"
    LITTLE = "little"


@dataclass(slots=True, frozen=True)
class Header:
    version: str
    content_key_length: int
    content_value_length: int
    content_byteorder: ByteOrder
    content_key_encoding: str


def parse_header(data: bytes) -> Header:
    try:
        header_data = data.decode(encoding="utf-8")
        header = json.loads(header_data)
    except (UnicodeDecodeError, json.JSONDecodeError) as ex:
        raise ProtocolException("invalid request, bad header data") from ex

    if (
        "content_key_length" not in header
        or "content_value_length" not in header
        or "content_byteorder" not in header
        or "content_key_encoding" not in header
    ):
        raise ProtocolException(
            "invalid request, must contain 'content_key_length', 'content_value_length', "
            "'content_byteorder', and 'content_key_encoding'"
        )

    if "version" not in header:
        version = "1"
    else:
        version = header["version"]

    return Header(
        version=version,
        content_key_length=header["content_key_length"],
        content_value_length=header["content_value_length"],
        content_byteorder=ByteOrder(header["content_byteorder"]),
        content_key_encoding=header["content_key_encoding"],
    )


class Command(enum.Enum):
    PUT = 0
    GET = 1
    DELETE = 2


@dataclass(slots=True, frozen=True)
class Request:
    command: Command
    key: str
    value: bytes | None


def parse_request(header: Header, data: bytes) -> Request:
    content_len = 1 + header.content_key_length + header.content_value_length

    if len(data) != content_len:
        raise ProtocolException("invalid request, content length is not correct")

    cmd = Command(int.from_bytes(data[0:1], byteorder=header.content_byteorder.value))
    key = data[1 : 1 + header.content_key_length].decode(header.content_key_encoding)
    value = data[
        1 + header.content_key_length : 1
        + header.content_key_length
        + header.content_value_length
    ]
    return Request(command=cmd, key=key, value=value)


def request_from_bytes(data: bytes) -> Request:
    proto_header = parse_protoheader(data)
    header = parse_header(data[2 : 2 + proto_header.header_length])
    return parse_request(header, data[2 + proto_header.header_length :])
