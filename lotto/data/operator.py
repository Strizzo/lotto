"""Read the operator's fixed historical snapshot from its public rolling ZIP."""
from hashlib import sha256
from zipfile import ZipFile

import pandas as pd

from lotto.data.loader import NUMBER_COLUMNS, preprocess_data

CUTOFF = pd.Timestamp('2025-03-20')
SNAPSHOT_END = pd.Timestamp('2026-11-27')
WHEELS = dict(BA='Bari', CA='Cagliari', FI='Firenze', GE='Genova', MI='Milano', NA='Napoli',
              PA='Palermo', RM='Roma', TO='Torino', VE='Venezia', RN='Nazionale')


def read_operator(path):
    with ZipFile(path) as archive, archive.open('storico.txt') as stream:
        df = pd.read_csv(stream, sep=r'\s+', keep_default_na=False, names=['date', 'wheel', *NUMBER_COLUMNS])
    df['date'] = pd.to_datetime(df.date, format='%Y/%m/%d')
    df = df[df.date <= SNAPSHOT_END].copy()
    df['wheel'] = df.wheel.map(WHEELS)
    draws = preprocess_data(df)
    if digest(draws) != '6af295a2365aae58e4bd83d15bba92d48327b4cbcf62d46bef0503eddfcc2aa1':
        raise ValueError("Operator archive differs from the audited snapshot through 2026-11-27")
    return draws


def digest(df):
    canonical = df.sort_values(['date', 'wheel']).to_csv(index=False, lineterminator='\n')
    return sha256(canonical.encode()).hexdigest()
