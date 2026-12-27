A saved Belgian structured communication is easy to mistype, and the last two digits are a modulo-97 check.

[![Checks](https://github.com/bde-labs/be-ogm-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/be-ogm-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/be-ogm-check be-ogm-check samples/clean.txt
pipx install git+https://github.com/bde-labs/be-ogm-check
python3 -B -m be_ogm_check samples/clean.txt
```

From a checkout of this project:

```sh
python3 -B -m be_ogm_check samples/clean.txt
```

```text
be-ogm-check 000000000097
```

`samples/bad-check.txt` is the same digits with check digits `00`. That file prints `error bad-check`.

## What it checks

The digital form is 12 digits. The paper form is three plus signs, 3 digits, a slash, 4 digits, a slash, 5 digits, and three plus signs. Both forms print the same 12 digits, and leading zeros stay.

The last two digits are the remainder of the first 10 digits divided by 97. When that remainder is 0, the check digits are `97`, not `00`. Remainder 1 is `01`. Digits `98` and `99` never pass. A `97` passes only when the remainder is 0.

A star, a space, a letter, or any other byte outside digits, `+`, and `/` is `bad-char`. A `+` or `/` in the wrong place, or any other length, is `bad-length`. More than 64 raw bytes is `too-large`. One trailing line feed is ignored. A carriage return is `bad-char`.

The layout pictures `123456789012` and `+++123/1234/12345+++` do not pass. The first 10 digits `1234567890` leave remainder 2, so the passing digits are `123456789002`. The first 10 digits `1231234123` leave remainder 28.

## Scope and non-goals

The tool reads one saved file and works offline. It does not look up a creditor, print a transfer form, or accept a star wrapper. It does not check an enterprise number or an IBAN. A path that cannot be read prints `error unreadable` and does not repeat the path.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. It uses the Python standard library and does not need a network connection.
