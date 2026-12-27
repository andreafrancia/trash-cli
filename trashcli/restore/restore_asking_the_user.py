from typing import TypeVar, Generic, Iterable, List, NamedTuple, Callable

from six.moves import range
from six import text_type

from trashcli.lib.my_input import Input
from trashcli.restore.index import Sequence
from trashcli.restore.output import Output
from trashcli.restore.output_event import Die, OutputEvent, Quit
from trashcli.restore.output_event import Exiting
from trashcli.restore.range import Range
from trashcli.restore.sequences import Sequences
from trashcli.restore.single import Single
from trashcli.restore.trashed_file import TrashedFile

SelectedFiles = NamedTuple('SelectedFiles', [
    ('files_to_restore', List[TrashedFile]),
    ('overwrite', bool),
])

Context = NamedTuple('Context', [
    ('trashed_files', List[TrashedFile]),
    ('overwrite', bool),
])

InputRead = NamedTuple('InputRead', [
    ('user_input', str),
    ('trashed_files', List[TrashedFile]),
    ('overwrite', bool),
])


class RestoreAskingTheUser(object):
    def __init__(self,
                 input,  # type: Input
                 restorer,
                 output,  # type: Output
                 ):
        self.input = input
        self.restorer = restorer
        self.output = output

    def read_user_input(self,
                        args,  # type: Context
                        ):  # type: (...) -> Either[OutputEvent, InputRead]
        try:
            user_input = self.input.read_input(
                "What file to restore [0..%d]: " % (
                        len(args.trashed_files) - 1))

        except KeyboardInterrupt:
            return Left(Quit())
        except EOFError:
            return Left(Quit())
        else:
            if user_input == "":
                return Left(Exiting("No files were restored"))
            else:
                return Right(
                    InputRead(user_input, args.trashed_files, args.overwrite))

    def restore_asking_the_user(self, trashed_files, overwrite):
        input = Right(Context(trashed_files, overwrite))
        compose(input, [
            self.read_user_input,
            trashed_files_to_restore,
            self.restore_selected_files,
        ]).on_error(
            lambda error: self.output.append_event(error))

    def restore_selected_files(self,
                               selected_files,  # type: SelectedFiles
                               ):  # type: (...) -> Either[Die, None]
        errors = []
        for trashed_file in selected_files.files_to_restore:
            try:
                self.restorer.restore_trashed_file(trashed_file,
                                                   selected_files.overwrite)
            except (IOError, OSError) as e:
                errors.append(text_type(e))
        if errors:
            return Left(Die(u'\n'.join(errors)))
        return Right(None)


Error = TypeVar('Error')
Value = TypeVar('Value')


def compose(input, funcs):
    for f in funcs:
        input = input.apply(f)
    return input


class Either(Generic[Error, Value]):
    def apply(self,
              f):  # type: (Callable[[Value], Either[Error, OutputValue]]) -> Either[Error, OutputValue]
        raise NotImplementedError()


class Left(Either, Generic[Error, Value]):
    def __init__(self,
                 error,  # type: Error
                 ):
        self.error = error

    def apply(self,
              f):  # type: (Callable[[Value], Either[Error, OutputValue]]) -> Either[Error, OutputValue]
        return self

    def on_error(self, f):
        return f(self.error)


OutputValue = TypeVar('OutputValue')


class Right(Either[Error, Value]):
    def __init__(self, value,  # type: Value
                 ):
        self.value = value

    def apply(self,
              f):  # type: (Callable[[Value], Either[Error, OutputValue]]) -> Either[Error, OutputValue]
        return f(self.value)

    def on_error(self, f):
        return self


def trashed_files_to_restore(input_read,  # type: InputRead
                             ):  # type: (...) -> Either[Die, SelectedFiles]
    try:
        sequences = parse_indexes(input_read.user_input,
                                  len(input_read.trashed_files))
        file_to_restore = [input_read.trashed_files[index] for index in
                           unique(sequences.all_indexes())]
        selected_files = SelectedFiles(file_to_restore, input_read.overwrite)
        return Right(selected_files)
    except InvalidEntry as e:
        return Left(Die("Invalid entry: %s" % e))


def unique(indexes):  # type: (Iterable[int]) -> List[int]
    result = []  # type: List[int]
    for index in indexes:
        if index not in result:
            result.append(index)
    return result


class InvalidEntry(Exception):
    pass


def parse_indexes(user_input,  # type: str
                  len_trashed_files,  # type: int
                  ):  # type: (...) -> Sequences
    indexes = user_input.split(',')
    sequences = []  # type: List[Sequence]
    for index in indexes:
        if "-" in index:
            first, last = index.split("-", 1)
            if first == "" or last == "":
                raise InvalidEntry("open interval: %s" % index)
            split = list(map(parse_int_index, (first, last)))
            sequences.append(Range(split[0], split[1]))
        else:
            int_index = parse_int_index(index)
            sequences.append(Single(int_index))
    result = Sequences(sequences)
    acceptable_values = range(0, len_trashed_files)
    for selected_index in result.all_indexes():
        if not selected_index in acceptable_values:
            raise InvalidEntry(
                "out of range %s..%s: %s" %
                (acceptable_values[0], acceptable_values[-1], selected_index))
    return result


def parse_int_index(text):  # type: (str) -> int
    try:
        return int(text)
    except ValueError:
        raise InvalidEntry("not an index: %s" % text)
