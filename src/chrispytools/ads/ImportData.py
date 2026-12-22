import csv

import numpy as np


def _to_number(value, complexdata):
    """Text of one cell to float, or complex for "magnitude / angle in degree". NaN if it is no number."""
    try:
        parts = value.split("/")
        if complexdata and len(parts) == 2:
            return float(parts[0]) * np.exp(1j * np.deg2rad(float(parts[1])))
        return float(parts[0] if complexdata else value)
    except ValueError:
        return np.nan


def ImportData(file, Rename=False, Rename_Table=None, Merge=False, MergeColumn="", complexdata=False):
    """
    Import an ASCII data file exported from ADS.

    The file is tab separated, each block starts with a header line and blocks are divided by an empty line::

        F0	Pin	dBm(HB.Vout[::,1])[2, ::]
        3	-10	1.21
        3	-9	2.20

    Parameters
    ----------
    file : str or path
        File to import.
    Rename : bool, optional
        Rename columns with `Rename_Table`.
    Rename_Table : dict, optional
        ``{part of the old column name: new name}``.
    Merge : bool, optional
        Join the blocks which start with the same value in the column `MergeColumn`.
    MergeColumn : str, optional
        Column which identifies blocks that belong together.
    complexdata : bool, optional
        Read cells of the form ``magnitude / angle`` (angle in degree) as complex numbers.

    Returns
    -------
    list of dict
        One dict ``{column name: list of values}`` per block. Cells which are no number are NaN.

    Examples
    --------
    ::

        Rename_Table = {"dBm(HB.Vout[::,1])": "Pout_1", "dBm(HB.Vout[::,3])": "Pout_3"}
        Data = ImportData("HB.txt", Rename=True, Rename_Table=Rename_Table, Merge=True, MergeColumn="F0")
    """
    blocks = []
    header = None

    with open(file, newline="") as handle:
        for row in csv.reader(handle, dialect="excel-tab"):
            # an empty line ends the block, the next line is a header again
            if not row:
                header = None
            elif header is None:
                header = row
                blocks.append({name: [] for name in header})
            else:
                for name, value in zip(header, row):
                    blocks[-1][name].append(_to_number(value, complexdata))

    if Rename:
        for block in blocks:
            for old, new in (Rename_Table or {}).items():
                for key in list(block):
                    if old in key and new:
                        block[new] = block.pop(key)

    if Merge:
        merged = {}
        for index, block in enumerate(blocks):
            values = block.get(MergeColumn)
            if not values:
                raise ValueError(f"Block {index} has no values in the merge column {MergeColumn!r}")
            merged.setdefault(values[0], {}).update(block)
        blocks = list(merged.values())

    return blocks
