import json
import pytest

from pykv.networking.protocol import (
    ByteOrder,
    Command,
    Header,
    ProtoHeader,
    ProtocolException,
    Request,
    parse_header,
    parse_protoheader,
    parse_request,
    request_from_bytes,
)


def test_parse_protoheader():
    data = int.to_bytes(125, length=2, byteorder="big")
    want = ProtoHeader(header_length=125)
    actual = parse_protoheader(data)
    assert want == actual


def test_parse_protoheader_too_short():
    data = int.to_bytes(8, length=1, byteorder="big")

    with pytest.raises(
        ProtocolException, match="invalid request, contains invalid proto header"
    ):
        _ = parse_protoheader(data)


def test_parse_header():
    data = json.dumps(
        {
            "version": "1",
            "content_key_length": 150,
            "content_value_length": 12500,
            "content_byteorder": "little",
            "content_key_encoding": "utf-8",
        }
    ).encode("utf-8")
    want = Header(
        version="1",
        content_key_length=150,
        content_value_length=12500,
        content_byteorder=ByteOrder.LITTLE,
        content_key_encoding="utf-8",
    )
    actual = parse_header(data)
    assert want == actual


def test_parse_header_decode_error():
    data = json.dumps(
        {
            "version": "1",
            "content_key_length": 150,
            "content_value_length": 12500,
            "content_byteorder": "little",
            "content_key_encoding": "utf-8",
        }
    ).encode("utf-32")

    with pytest.raises(ProtocolException, match="invalid request, bad header data"):
        _ = parse_header(data)


def test_parse_header_json_error():
    data = "not json".encode("utf-32")

    with pytest.raises(ProtocolException, match="invalid request, bad header data"):
        _ = parse_header(data)


def test_parse_header_key_error():
    data = json.dumps(
        {
            "content_length": 12500,
            "content_encoding": "utf-8",
        }
    ).encode("utf-8")

    with pytest.raises(
        ProtocolException,
        match="invalid request, must contain 'content_key_length', 'content_value_length', 'content_byteorder', and 'content_key_encoding'",
    ):
        _ = parse_header(data)


def test_parse_request():
    cmd = Command.PUT.value.to_bytes(length=1, byteorder="little")
    key = "150".encode("utf-8")
    value = "a value to store".encode("utf-8")
    data = b"".join([cmd, key, value])
    header = Header(
        version="1",
        content_key_length=len(key),
        content_key_encoding="utf-8",
        content_byteorder=ByteOrder.LITTLE,
        content_value_length=len(value),
    )
    want = Request(
        command=Command.PUT, key="150", value="a value to store".encode("utf-8")
    )
    actual = parse_request(header, data)
    assert want == actual


def test_request_from_bytes():
    key = "150".encode("utf-8")
    value = "a value to store".encode("utf-8")
    command = Command.PUT.value.to_bytes(length=1, byteorder="big")
    header = json.dumps(
        {
            "content_key_length": len(key),
            "content_value_length": len(value),
            "content_byteorder": ByteOrder.BIG.value,
            "content_key_encoding": "utf-8",
        }
    ).encode("utf-8")
    header_length = len(header).to_bytes(length=2, byteorder="big")
    data = b"".join([header_length, header, command, key, value])
    want = Request(command=Command.PUT, key="150", value=b"a value to store")
    actual = request_from_bytes(data)
    assert want == actual
