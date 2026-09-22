class DataType:
    """Base Data Type"""


class LogicDT(DataType):
    """Represents boolean logic values"""


class NumberDT(DataType):
    """Represents integer and float numbers"""


class TextDT(DataType):
    """Represents text that consists of multiple characters strung together"""


class SequenceDT(DataType):
    """Represents a sequence of a defined data type"""


class MappingDT(DataType):
    """Represents a mapping with one data type for keys and another for values"""
