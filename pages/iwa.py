"""IWA archive framing on top of raw protobuf wire messages."""

from __future__ import annotations

from dataclasses import dataclass

from .protobuf import Message, ProtobufError, encode_varint, read_varint
from .snappy import compress_iwork, decompress_iwork


@dataclass
class MessageInfo:
    field: object
    message: Message
    type_id: int
    length: int

    def update_length(self, length: int) -> None:
        length_field = self.message.one(3)
        if length_field is None:
            raise ProtobufError("MessageInfo lacks required length field 3")
        length_field.set_varint(length)
        self.field.children = self.message
        self.field.dirty = True
        self.length = length


@dataclass
class ArchiveSegment:
    header: Message
    header_original: bytes
    identifier: int
    infos: list[MessageInfo]
    payloads: list[Message]
    payload_originals: list[bytes]

    def encode(self) -> bytes:
        encoded_payloads = [p.encode() for p in self.payloads]
        for info, payload in zip(self.infos, encoded_payloads):
            if info.length != len(payload):
                info.update_length(len(payload))
        header = self.header.encode()
        return encode_varint(len(header)) + header + b"".join(encoded_payloads)


@dataclass
class IWAFile:
    segments: list[ArchiveSegment]
    decoded_sizes: list[int]
    compressed_original: bytes = b""
    decoded_original: bytes = b""

    @classmethod
    def parse(cls, data: bytes) -> "IWAFile":
        decoded, decoded_sizes = decompress_iwork(data)
        segments: list[ArchiveSegment] = []
        pos = 0
        while pos < len(decoded):
            header_length, pos = read_varint(decoded, pos)
            if pos + header_length > len(decoded):
                raise ProtobufError("truncated ArchiveInfo")
            header_bytes = decoded[pos : pos + header_length]
            pos += header_length
            header = Message.parse(header_bytes)
            identifier_field = header.one(1)
            identifier = int(identifier_field.value) if identifier_field else 0
            infos: list[MessageInfo] = []
            for info_field in header.get(2):
                if info_field.wire_type != 2:
                    raise ProtobufError("ArchiveInfo.message_infos is not a message")
                info_message = Message.parse(bytes(info_field.value))
                info_field.children = info_message
                type_field, length_field = info_message.one(1), info_message.one(3)
                if type_field is None or length_field is None:
                    raise ProtobufError("MessageInfo missing type or length")
                infos.append(MessageInfo(info_field, info_message, int(type_field.value), int(length_field.value)))
            payloads: list[Message] = []
            originals: list[bytes] = []
            for info in infos:
                end = pos + info.length
                if end > len(decoded):
                    raise ProtobufError("truncated archive payload")
                raw = decoded[pos:end]
                originals.append(raw)
                payloads.append(Message.parse(raw))
                pos = end
            segments.append(ArchiveSegment(header, header_bytes, identifier, infos, payloads, originals))
        return cls(segments, decoded_sizes, data, decoded)

    def encode_decoded(self) -> bytes:
        return b"".join(segment.encode() for segment in self.segments)

    def encode(self) -> bytes:
        decoded = self.encode_decoded()
        if self.compressed_original and decoded == self.decoded_original:
            return self.compressed_original
        sizes = self.decoded_sizes if sum(self.decoded_sizes) == len(decoded) else None
        return compress_iwork(decoded, sizes)

    def type_ids(self) -> list[int]:
        return [info.type_id for segment in self.segments for info in segment.infos]
