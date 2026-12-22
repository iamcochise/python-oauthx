import enum


class Encoding(str, enum.Enum):
    JSON = 'json'
    FORM = 'form'