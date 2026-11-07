import csv
import json

import numpy as np
import pytest
from PIL import Image

from vlm_probe.data import read_manifest, sha256
from vlm_probe.metrics import classification, paired_comparison
from vlm_probe.prompts import conditions, strip_diacritics


def test_pairing_and_direction():
    y = np.array([0, 0, 1, 1])
    a = np.array([0, 1, 1, 0])
    b = np.array([0, 0, 1, 1])
    result = paired_comparison(y, a, b)
    assert result['delta_accuracy_b_minus_a'] == .5
    assert result['b_only_correct'] == 2
    same = paired_comparison(y, a, a)
    assert same['paired_stratified_bootstrap_95ci'] == [0, 0]
    assert same['prediction_agreement'] == 1


def test_macro_metric_detects_majority_collapse():
    result = classification([0, 0, 0, 1], [0, 0, 0, 0], 2)
    assert result['accuracy'] == .75
    assert result['balanced_accuracy'] == .5
    assert result['macro_f1'] == pytest.approx(3 / 7)


def test_diacritics_and_prompt_alignment():
    assert strip_diacritics('Đường phố, đèn đỏ') == 'Duong pho, den do'
    classes = [dict(id='cat', en='cat', vi='mèo'), dict(id='dog', en='dog', vi='chó')]
    groups = conditions(classes)
    assert len(groups) == 12
    for lang in ('en', 'vi', 'vi_nodiac'):
        assert groups[f'{lang}_ensemble'][0] == groups[f'{lang}_t0'][0]
    assert groups['vi_nodiac_t0'][0] == ['anh chup meo.', 'anh chup cho.']


def test_manifest_detects_mislabeled_ids_and_modified_images(tmp_path):
    image = tmp_path / 'cat.png'
    Image.new('RGB', (8, 8), 'red').save(image)
    (tmp_path / 'classes.json').write_text(json.dumps([
        dict(id='cat', en='cat', vi='mèo'), dict(id='dog', en='dog', vi='chó')]))
    row = dict(id='one', image='cat.png', label='cat', split='dev', sha256=sha256(image))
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
