import os

from hashids import Hashids


hashids = Hashids(
    salt=os.getenv('HASHIDS_SALT', ''),
    min_length=12,
)


def encode_id(value: int) -> str:
    public_id: str = hashids.encode(value)
    return public_id


def decode_id(value: str) -> int:
    decoded: tuple[int, ...] = hashids.decode(value)
    if len(decoded) != 1:
        raise ValueError('Invalid public identifier')
    return decoded[0]
