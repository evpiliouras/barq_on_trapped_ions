import numpy as np
import pandas as pd
import ast
import re

# Qubit ordering is different in the QSCOUT system.

QUBIT_MAP = {
    '2': '0',
    '0': '1',
    '1': '2',
    '3': '3'
}

GATETIME_DF = pd.DataFrame([
    {'Beams':'Coprop.', 'Pulse': 'Constant', 'Gate time (μs)': 25},
    {'Beams':'Counterprop.', 'Pulse': 'Constant', 'Gate time (μs)': 10},
    {'Beams':'Coprop.', 'Pulse': 'BARQ', 'Gate time (μs)': 100},
    {'Beams':'Counterprop.', 'Pulse': 'BARQ', 'Gate time (μs)': 40},
]).pivot(
    index = 'Beams',
    columns= 'Pulse',
    values='Gate time (μs)')


def get_qscout_pulse_rescaling(control_dict, amp_scale):

    """
    Returns the pulse rescaling gate time ratio.
       Gate time is in units of the pi time
    """

    max_SCQC = np.max(np.abs(control_dict['omega']))

    gate_time_ratio = (max_SCQC/np.pi) * (1/amp_scale)

    return gate_time_ratio


def line_to_dict(line):

    pattern = r'(\w+(?: \w+)*) = (\[.*?\]|[\d.]+)'

    line_dict = {}

    for match in re.findall(pattern, line):
        key, value = match

        value = ast.literal_eval(value)

        if isinstance(value, list):
            for idx, list_value in enumerate(value):
                line_dict[f'{key}: q[{idx}]'] = list_value
        else:
            line_dict[key] = value

    return line_dict


def get_dataframe_from_file(filepath):

    line_dicts = []

    with open(filepath) as file:

        for line in file:
            if line.startswith('#') or line.startswith('q'):
                continue

            line_dicts.append(line_to_dict(line))

    return pd.DataFrame(line_dicts)


def get_colspec(text):

    new_text = text.replace("<ColumnSpec>", "").replace("</ColumnSpec>", "")
    colnames = [name.strip() for name in new_text.split(",")]

    colnames[0] = colnames[0].lstrip('#').strip()

    return colnames


def expfile_to_dataframe(filename):

    data_items = []
    colnames = None

    with open(filename) as file:

        for line in file:
            if "ColumnSpec" in line:
                colnames = get_colspec(line)

            if not line.startswith('#'):
                data_items.append(line)

    data_dicts = []

    for data_str in data_items:

        data_split = data_str.split('\t')

        data_dict_item = dict(zip(colnames, data_split))

        data_dicts.append(data_dict_item)

    df = pd.DataFrame(data_dicts)
    df = df.apply(pd.to_numeric, errors='coerce')

    return df


def get_nominal_sequence(length):

    seq = [0.5, 1, 0.5, 0]

    nominal_seq = np.zeros(length)

    for k in range(length):

        nominal_seq[k] = seq[k % 4]

    return nominal_seq
