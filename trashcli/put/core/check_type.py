from enum import Enum


class CheckType(Enum):
    NoCheck = 'NoCheck'
    TopTrashDirCheck = 'TopTrashDirCheck'
    AltTopTrashDirCheck = 'AltTopTrashDirCheck'


NoCheck = CheckType.NoCheck
TopTrashDirCheck = CheckType.TopTrashDirCheck
AltTopTrashDirCheck = CheckType.AltTopTrashDirCheck
