import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bt_power import parse_live, node_type, match_image, live_url, norm_name, strip_prefix  # noqa: E402

SAMPLE = {
    'chanTable': '<table></table>',
    'chanGraph': [
        {'ch_name': '4 Pool Pump', 'value': 1049, 'colour': '#7BCF62', 'kwh': 1.373, 'ctype': '0'},
        {'ch_name': '2  Mains Gen (B)', 'value': 384, 'colour': '#F2DA93', 'kwh': 3.767, 'ctype': '0'},
        {'ch_name': '24 Solar Phase B Gen', 'value': -490, 'colour': '#2A20BD', 'kwh': -2.199, 'ctype': '4'},
        {'ch_name': '2 Garage 3wire', 'value': 73, 'colour': '#4C8E06', 'kwh': 2716.49, 'ctype': '1'},
        {'ch_name': '01021401 Voltage', 'value': 112, 'colour': '#8158B2', 'kwh': 4254.056, 'ctype': '3'},
        {'ch_name': 'Wind Speed', 'value': 0, 'colour': '#3985C3', 'kwh': 0.015, 'ctype': '9'},
    ],
}


def test_parse_basic():
    chans = parse_live(SAMPLE)
    assert len(chans) == 6
    pump = chans[0]
    assert pump['name'] == '4 Pool Pump'
    assert pump['value'] == 1049 and pump['kwh'] == 1.373 and pump['ctype'] == '0'
    # double space in the Dashbox name is collapsed
    assert chans[1]['name'] == '2 Mains Gen (B)'
    assert chans[2]['value'] == -490


def test_parse_accepts_json_text_and_bytes():
    import json
    text = json.dumps(SAMPLE)
    assert len(parse_live(text)) == 6
    assert len(parse_live(text.encode('utf-8'))) == 6


def test_parse_rejects_bad_payload():
    with pytest.raises(ValueError):
        parse_live({'nothing': []})
    with pytest.raises(ValueError):
        parse_live({'chanGraph': 'nope'})
    with pytest.raises(ValueError):
        parse_live('[]')


def test_parse_skips_unnamed_and_bad_numbers():
    chans = parse_live({'chanGraph': [
        {'ch_name': '', 'value': 1, 'kwh': 1, 'ctype': '0'},
        'junk',
        {'ch_name': 'X', 'value': 'abc', 'kwh': None, 'ctype': 0},
    ]})
    assert len(chans) == 1
    assert chans[0]['value'] is None and chans[0]['kwh'] is None and chans[0]['ctype'] == '0'


def test_node_type_mapping():
    assert node_type('0') == 'bt_power'
    assert node_type('4') == 'bt_power'
    assert node_type('3') == 'bt_voltage'
    for ct in ('1', '6', '7', '8', '9', '42', ''):
        assert node_type(ct) == 'bt_sensor'


def test_addresses_valid_unique_and_stable_under_reorder():
    chans = parse_live(SAMPLE)
    addrs = {c['name']: c['address'] for c in chans}
    assert len(set(addrs.values())) == len(addrs)
    for a in addrs.values():
        assert len(a) <= 14 and a.isalnum() and a == a.lower()
    reordered = dict(SAMPLE, chanGraph=list(reversed(SAMPLE['chanGraph'])))
    again = {c['name']: c['address'] for c in parse_live(reordered)}
    assert again == addrs


def test_duplicate_names_get_distinct_addresses():
    dup = {'chanGraph': [
        {'ch_name': 'Same', 'value': 1, 'kwh': 1, 'ctype': '0'},
        {'ch_name': 'same ', 'value': 2, 'kwh': 2, 'ctype': '0'},
    ]}
    a, b = parse_live(dup)
    assert a['address'] != b['address']


def test_match_image_by_name_with_or_without_number():
    urls = {norm_name('Pool Pump'): 'http://x/pump.png'}
    files = {norm_name('Dryer'): 'Dryer.jpg'}
    assert match_image('4 Pool Pump', urls, files) == 'http://x/pump.png'
    assert match_image('6 Dryer', urls, files) == 'file: Dryer.jpg'
    assert match_image('7 Microwave', urls, files) is None


def test_match_image_url_beats_file_and_full_name_works():
    urls = {norm_name('4 Pool Pump'): 'https://x/a.png'}
    files = {norm_name('Pool Pump'): 'Pool Pump.jpg'}
    assert match_image('4  Pool   Pump', urls, files) == 'https://x/a.png'


def test_helpers():
    assert strip_prefix('4 Pool Pump') == 'pool pump'
    assert strip_prefix('01021401 Voltage') == 'voltage'
    assert live_url(' 192.168.1.150 ', 80) == 'http://192.168.1.150:80/index.php/pages/search/getLive/'
