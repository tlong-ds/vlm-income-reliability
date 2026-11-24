import csv
import json

import numpy as np
import pytest
from PIL import Image

from vlm_probe.data import read_manifest, sha256
from vlm_probe.metrics import classification, paired_bootstrap
from vlm_probe.prompts import conditions, load_pool, prompt_rows, strip_diacritics


def test_pairing_and_direction():
    y = np.array([0, 0, 1, 1])
    a = np.array([0, 1, 1, 0])
    b = np.array([0, 0, 1, 1])
    assert paired_bootstrap(y, a, b)['delta_accuracy'] == .5
    same = paired_bootstrap(y, a, a)
    assert same['ci95'] == [0, 0] and same['agreement'] == 1


def test_macro_metric_detects_majority_collapse():
    result = classification([0, 0, 0, 1], [0, 0, 0, 0], 2)
    assert result['accuracy'] == .75
    assert result['macro_f1'] == pytest.approx(3 / 7)


def test_diacritics_and_prompt_alignment():
    assert strip_diacritics('Đường phố, đèn đỏ') == 'Duong pho, den do'
    classes = [dict(id='cat', en='cat', vi='mèo'), dict(id='dog', en='dog', vi='chó')]
    rows = prompt_rows(classes)
    groups = conditions(rows)
    assert len(rows) == 9 and len(groups) == 12
    assert groups['vi_ensemble'] == [3, 4, 5] and groups['vi_t1'] == [4]
    assert rows[6]['prompts'] == ['anh chup meo.', 'anh chup cho.']


def test_pool_file_languages_and_missing_names(tmp_path):
    path = tmp_path / 'pool.json'
    path.write_text(json.dumps({'templates': {'en': ['a photo of a {label}.', '{label}']}}))
    pool = load_pool(path)
    rows = prompt_rows([dict(id='cat', en='cat')], pool)  # no vi name needed
    assert [r['condition'] for r in rows] == ['en_t0', 'en_t1']
    assert list(conditions(rows)) == ['en_t0', 'en_t1', 'en_ensemble']
    with pytest.raises(ValueError, match="lack 'vi'"):
        prompt_rows([dict(id='cat', en='cat')])
    path.write_text(json.dumps({'templates': {'en': ['no placeholder']}}))
    with pytest.raises(ValueError, match='templates'):
        load_pool(path)


def test_manifest_detects_mislabeled_ids_and_modified_images(tmp_path):
    image = tmp_path / 'cat.png'
    Image.new('RGB', (8, 8), 'red').save(image)
    (tmp_path / 'classes.json').write_text(json.dumps([
        dict(id='cat', en='cat', vi='mèo'), dict(id='dog', en='dog', vi='chó')]))
    row = dict(id='one', image='cat.png', label='cat', sha256=sha256(image))  # split optional
    manifest = tmp_path / 'manifest.csv'

    def write():
        with manifest.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(row))
            w.writeheader()
            w.writerow(row)

    write()
    assert read_manifest(manifest)[1][0]['label'] == 'cat'
    row['label'] = 'missing'
    write()
    with pytest.raises(ValueError, match='Invalid label'):
        read_manifest(manifest)
    row['label'] = 'cat'
    write()
    Image.new('RGB', (8, 8), 'blue').save(image)
    with pytest.raises(ValueError, match='hash mismatch'):
        read_manifest(manifest)
