import random
import subprocess
import sys
import unittest

from be_ogm_check.cli import decide

CLEAN = b'be-ogm-check 000000000097\n'
USAGE = b'usage: be-ogm-check <file>\n'
HELP = (
    b'be-ogm-check <file>\n\n'
    b'Check one saved Belgian structured communication.\n'
    b'The digital form is 12 digits. The paper form is three plus signs, 3 digits, a slash, 4 digits, a slash, 5 digits, and three plus signs.\n'
    b'The last two digits are the remainder of the first 10 digits divided by 97, or 97 when the remainder is 0.\n'
    b'A match prints be-ogm-check and those 12 digits.\n'
)


def run(*args, stdin=b'', columns=None, module='be_ogm_check'):
    env = None if columns is None else {'COLUMNS': str(columns)}
    return subprocess.run([sys.executable, '-B', '-m', module, *args],
                          input=stdin, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=env)


class Tests(unittest.TestCase):
    def test_same_canonical_line(self):
        self.assertEqual(decide(b'000000000097'), decide(b'+++000/0000/00097+++'))

    def test_sketch_body_leaves_28(self):
        self.assertEqual(int('1231234123') % 97, 28)
        self.assertEqual(decide(b'123123412345'), (b'error bad-check\n', 1))

    def test_body_1234567890_leaves_2(self):
        self.assertEqual(int('1234567890') % 97, 2)

    def test_missing_path_unreadable(self):
        result = run('missing-path-marker')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))

    def test_directory_unreadable(self):
        result = run('samples')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))

    def assert_usage(self, *args):
        result = run(*args)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'', USAGE, 2))

    def test_no_args_usage(self):
        self.assert_usage()

    def test_two_args_usage(self):
        self.assert_usage('one', 'two')

    def test_unknown_flag_usage(self):
        self.assert_usage('-x')

    def test_double_dash_usage(self):
        self.assert_usage('--')

    def test_newline_argument_one_stderr_line(self):
        self.assert_usage('one\ntwo', 'three')

    def test_help_short(self):
        result = run('-h')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (HELP, b'', 0))
        self.assertEqual(len(HELP), 364)

    def test_help_long(self):
        result = run('--help')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (HELP, b'', 0))

    def test_help_with_extra_is_usage(self):
        self.assert_usage('-h', 'samples/clean.txt')

    def test_help_columns(self):
        a, b = run('--help', columns=40), run('--help', columns=120)
        self.assertEqual((a.stdout, b.stdout), (HELP, HELP))
        self.assertEqual(b' '.join(a.stdout.split()), b' '.join(b.stdout.split()))

    def test_dash_path_is_not_stdin(self):
        result = run('-', stdin=b'000000000097')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))

    def test_module_main(self):
        result = run('samples/clean.txt')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (CLEAN, b'', 0))

    def test_module_cli(self):
        result = run('samples/clean.txt', module='be_ogm_check.cli')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (CLEAN, b'', 0))

    def test_cli_main_guard(self):
        result = subprocess.run([sys.executable, '-B', 'be_ogm_check/cli.py', 'samples/clean.txt'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (CLEAN, b'', 0))

    def test_sample_clean(self):
        result = run('samples/clean.txt')
        self.assertEqual((result.stdout, result.returncode), (CLEAN, 0))

    def test_sample_bad_check(self):
        result = run('samples/bad-check.txt')
        self.assertEqual((result.stdout, result.returncode), (b'error bad-check\n', 1))

    def test_error_does_not_echo_marker(self):
        output, code = decide(b'NOT-A-CODE')
        self.assertEqual((output, code), (b'error bad-char\n', 1))
        self.assertNotIn(b'NOT-A-CODE', output)

    def test_leading_zeros_kept(self):
        self.assertEqual(decide(b'000000000097'), (CLEAN, 0))

    def test_fuzz_seed_closed_set(self):
        rng = random.Random(97)
        allowed = {b'error bad-char\n', b'error bad-length\n', b'error bad-check\n', b'error too-large\n'}
        for _ in range(200):
            raw = bytes(rng.randrange(256) for _ in range(rng.randrange(80)))
            output, code = decide(raw)
            if code == 0:
                digits = output[len(b'be-ogm-check '):-1]
                paper = b'+++' + digits[:3] + b'/' + digits[3:7] + b'/' + digits[7:] + b'+++'
                self.assertEqual(decide(paper), (output, 0))
            else:
                self.assertEqual(code, 1)
                self.assertIn(output, allowed)

    def test_usage_exit_2_no_stdout(self):
        self.assert_usage('one', 'two')

    def test_newline_path_is_unreadable(self):
        result = run('missing\npath')
        self.assertEqual((result.stdout, result.stderr, result.returncode), (b'error unreadable\n', b'', 1))


CASES = {
    'digital_remainder_0_passes': (b'000000000097', CLEAN),
    'paper_remainder_0_passes': (b'+++000/0000/00097+++', CLEAN),
    'remainder_1_passes': (b'000000000101', b'be-ogm-check 000000000101\n'),
    'remainder_1_paper_passes': (b'+++000/0000/00101+++', b'be-ogm-check 000000000101\n'),
    'remainder_1_wrong_digit_fails': (b'000000000102', b'error bad-check\n'),
    'zero_written_as_00_fails': (b'000000000000', b'error bad-check\n'),
    '97_when_remainder_is_1_fails': (b'000000000197', b'error bad-check\n'),
    'body_97_remainder_0_passes': (b'000000009797', b'be-ogm-check 000000009797\n'),
    'body_97_written_as_00_fails': (b'000000009700', b'error bad-check\n'),
    'remainder_96_passes': (b'000000009696', b'be-ogm-check 000000009696\n'),
    'remainder_10_passes': (b'000000001010', b'be-ogm-check 000000001010\n'),
    'sketch_paper_fails': (b'+++123/1234/12345+++', b'error bad-check\n'),
    'sketch_digital_fails': (b'123456789012', b'error bad-check\n'),
    'remainder_2_passes': (b'123456789002', b'be-ogm-check 123456789002\n'),
    'check_98_fails': (b'000000000098', b'error bad-check\n'),
    'check_99_fails': (b'000000000099', b'error bad-check\n'),
    'star_bad_char': (b'***000/0000/00097+++', b'error bad-char\n'),
    'space_bad_char': (b'000000000097 ', b'error bad-char\n'),
    'letter_bad_char': (b'00000000009a', b'error bad-char\n'),
    'unicode_digit_bad_char': (('00000000009' + chr(0x0667)).encode(), b'error bad-char\n'),
    'nul_bad_char': (chr(0).encode(), b'error bad-char\n'),
    'tab_bad_char': (b'\t', b'error bad-char\n'),
    'dot_bad_char': (b'.', b'error bad-char\n'),
    'colon_bad_char': (b':', b'error bad-char\n'),
    'misplaced_slash_bad_length': (b'12345678901/', b'error bad-length\n'),
    'short_plus_wrapper_bad_length': (b'++000/0000/00097+++', b'error bad-length\n'),
    'four_plus_wrapper_bad_length': (b'++++000/0000/00097+++', b'error bad-length\n'),
    'wrong_groups_bad_length': (b'+++0000/000/00097+++', b'error bad-length\n'),
    'eleven_digits_bad_length': (b'0' * 11, b'error bad-length\n'),
    'thirteen_digits_bad_length': (b'0' * 13, b'error bad-length\n'),
    'twenty_digits_bad_length': (b'0' * 20, b'error bad-length\n'),
    'empty_bad_length': (b'', b'error bad-length\n'),
    'lone_lf_bad_length': (b'\n', b'error bad-length\n'),
    'cr_bad_char': (b'\r', b'error bad-char\n'),
    'crlf_bad_char': (b'000000000097\r\n', b'error bad-char\n'),
    'two_lf_bad_char': (b'000000000097\n\n', b'error bad-char\n'),
    'lf_in_middle_bad_char': (b'000000\n000097', b'error bad-char\n'),
    'too_large_65': (b'0' * 65, b'error too-large\n'),
    'too_large_even_if_prefix_valid': (b'000000000097' + b'0' * 53, b'error too-large\n'),
    'sixty_four_digits_bad_length': (b'0' * 64, b'error bad-length\n'),
    'one_trailing_lf_stripped': (b'000000000097\n', CLEAN),
}


def make_case(raw, expected):
    def test(self):
        self.assertEqual(decide(raw), (expected, 1 if expected.startswith(b'error ') else 0))
    return test


for name, (raw, expected) in CASES.items():
    setattr(Tests, 'test_' + name, make_case(raw, expected))
