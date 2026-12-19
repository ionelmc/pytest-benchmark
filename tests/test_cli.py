import json
import sys
from collections import namedtuple
from pathlib import Path

import pytest
from _pytest.legacypath import Testdir
from _pytest.pytester import LineMatcher

pytest_plugins = ('pytester',)

THIS = Path(__file__)
STORAGE = THIS.with_name('test_storage')


@pytest.fixture
def testdir(testdir, monkeypatch):
    return namedtuple('testdir', ['makepyfile', 'runpytest_subprocess', 'tmpdir', 'run'])(
        testdir.makepyfile,
        testdir.runpytest_subprocess,
        testdir.tmpdir,
        lambda bin, *args: testdir.run(bin + '.exe' if sys.platform == 'win32' else bin, *args),
    )


def test_help(testdir):
    result = testdir.run('py.test-benchmark', '--help')
    result.stdout.fnmatch_lines(
        [
            'usage: py.test-benchmark *',
            '                         {help,list,compare} ...',
            '',
            "pytest_benchmark's management commands.",
            '',
            'option*:',
            '  -h*, --help [[]COMMAND[]]*',
            '  --storage*, -s URI*',
            '                        file://path or elasticsearch+http[s]://host1,host2/[in',
            '                        dex/doctype?project_name=Project] (when --benchmark-',
            '                        save or --benchmark-autosave are used). For backwards',
            '                        compatibility unexpected values are converted to',
            "                        file://<value>. Default: 'file://./.benchmarks'.",
            '  --verbose, -v         Dump diagnostic and progress information.',
            '',
            'commands:',
            '  {help,list,compare}',
            '    help                Display help and exit.',
            '    list                List saved runs.',
            '    compare             Compare saved runs.',
        ]
    )
    assert result.ret == 0


def test_help_command(testdir):
    result = testdir.run('py.test-benchmark', 'help')
    result.stdout.fnmatch_lines(
        [
            'usage: py.test-benchmark help [-h] [command]',
            '',
            'Display help and exit.',
            '',
            'positional arguments:',
            '  command',
            '',
            'option*:',
            '  -h, --help  show this help message and exit',
        ]
    )


@pytest.mark.parametrize('args', ['list --help', 'help list'])
def test_help_list(testdir, args):
    result = testdir.run('py.test-benchmark', *args.split())
    result.stdout.fnmatch_lines(
        [
            'usage: py.test-benchmark list [-h]',
            '',
            'List saved runs.',
            '',
            'option*:',
            '  -h, --help  show this help message and exit',
        ]
    )
    assert result.ret == 0


@pytest.mark.parametrize('args', ['compare --help', 'help compare'])
def test_help_compare(testdir, args):
    result = testdir.run('py.test-benchmark', *args.split())
    result.stdout.fnmatch_lines(
        [
            'usage: py.test-benchmark compare [-h] [--sort COL] [--group-by LABEL]',
            '                                 [--columns LABELS] [--name FORMAT]',
            '                                 [--time-unit COLUMN]',
            '                                 [--histogram [FILENAME-PREFIX]]',
            '                                 [--between COLUMNS] [--csv [FILENAME]]',
            '                                 [-k EXPR] [--fail EXPR]',
            '                                 [[]glob_or_file *[]]',
            '',
            'Compare saved runs.',
            '',
            'positional arguments:',
            '  glob_or_file          Glob or exact path for JSON files. If not specified',
            '                        all runs are loaded.',
            '',
            'option*:',
            '  -h, --help            show this help message and exit',
            "  --sort COL            Column to sort on. Can be one of: 'min', 'max',",
            "                        'mean', 'stddev', 'name', 'fullname'. Default: 'min'",
            "  --group-by LABEL      How to group tests. Can be one of: 'group', 'name',",
            "                        'fullname', 'func', 'fullfunc', 'param' or",
            "                        'param:NAME', where NAME is the name passed to",
            "                        @pytest.parametrize. Default: 'group'",
            '  --columns LABELS      Comma-separated list of columns to show in the result',
            "                        table. Default: 'min, max, mean, stddev, median, iqr,",
            "                        outliers, ops, rounds, iterations'",
            "  --name FORMAT         How to format names in results. Can be one of 'short',",
            "                        'normal', 'long', or 'trial'. Default: 'normal'",
            "  --time-unit COLUMN    Unit to scale the results to. Available units: 'ns',",
            "                        'us', 'ms', 's'. Default: 'auto'.",
            '  --histogram [FILENAME-PREFIX]',
            '                        Plot graphs of min/max/avg/stddev over time in',
            '                        FILENAME-PREFIX-test_name.svg. If FILENAME-PREFIX',
            "                        contains slashes ('/') then directories will be",
            "                        created. Default: 'benchmark_*'",
            '  --between COLUMNS     Compare same-named benchmarks across different source',
            '                        files. Takes a comma-separated list of metric columns',
            '                        to compare (e.g. min,mean,ops).',
            "  --csv [FILENAME]      Save a csv report. If FILENAME contains slashes ('/')",
            '                        then directories will be created. Default:',
            "                        'benchmark_*'",
            '  -k EXPR               Only show benchmarks matching the given expression.',
            "                        Uses the same syntax as pytest's -k option (e.g. 'foo",
            "                        and not bar').",
            '  --fail EXPR           Fail if the second run regresses against the first',
            '                        (e.g. mean:5% or min:0.001 seconds). Can be repeated.',
            '',
            'examples:',
            '',
            "    pytest-benchmark compare 'Linux-CPython-3.5-64bit/*'",
            '',
            "        Loads all benchmarks ran with that interpreter. Note the special quoting that disables your shell's glob",
            '        expansion.',
            '',
            '    pytest-benchmark compare 0001',
            '',
            '        Loads first run from all the interpreters.',
            '',
            '    pytest-benchmark compare /foo/bar/0001_abc.json /lorem/ipsum/0001_sir_dolor.json',
            '',
            '        Loads runs from exactly those files.',
        ]
    )
    assert result.ret == 0


def test_hooks(testdir: Testdir):
    testdir.makepyfile(
        conftest="""
def pytest_benchmark_scale_unit(config, unit, benchmarks, best, worst, sort):
    return '', 1
    """
    )
    result = testdir.run('py.test-benchmark', '--storage', STORAGE, 'list')
    assert result.stderr.lines == []
    result.stdout.fnmatch_lines(
        [
            '*0001_*.json',
            '*0002_*.json',
            '*0003_*.json',
            '*0004_*.json',
            '*0005_*.json',
            '*0006_*.json',
            '*0007_*.json',
            '*0008_*.json',
            '*0009_*.json',
            '*0010_*.json',
            '*0011_*.json',
            '*0012_*.json',
            '*0013_*.json',
            '*0014_*.json',
            '*0015_*.json',
            '*0016_*.json',
            '*0017_*.json',
            '*0018_*.json',
            '*0019_*.json',
            '*0020_*.json',
            '*0021_*.json',
            '*0022_*.json',
            '*0023_*.json',
            '*0024_*.json',
            '*0025_*.json',
            '*0026_*.json',
            '*0027_*.json',
            '*0028_*.json',
            '*0029_*.json',
            '*0030_*.json',
        ]
    )
    assert result.ret == 0


def test_list(testdir):
    result = testdir.run('py.test-benchmark', '--storage', STORAGE, 'list')
    assert result.stderr.lines == []
    result.stdout.fnmatch_lines(
        [
            '*0001_*.json',
            '*0002_*.json',
            '*0003_*.json',
            '*0004_*.json',
            '*0005_*.json',
            '*0006_*.json',
            '*0007_*.json',
            '*0008_*.json',
            '*0009_*.json',
            '*0010_*.json',
            '*0011_*.json',
            '*0012_*.json',
            '*0013_*.json',
            '*0014_*.json',
            '*0015_*.json',
            '*0016_*.json',
            '*0017_*.json',
            '*0018_*.json',
            '*0019_*.json',
            '*0020_*.json',
            '*0021_*.json',
            '*0022_*.json',
            '*0023_*.json',
            '*0024_*.json',
            '*0025_*.json',
            '*0026_*.json',
            '*0027_*.json',
            '*0028_*.json',
            '*0029_*.json',
            '*0030_*.json',
        ]
    )
    assert result.ret == 0


@pytest.mark.parametrize(
    ('name', 'name_pattern_generator'),
    [
        ('short', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)'),
        ('long', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)'),
        ('normal', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)'),
        ('trial', lambda n: f'{n:04}*'),
    ],
)
def test_compare(testdir, name, name_pattern_generator):
    result = testdir.run(
        'py.test-benchmark',
        '--storage',
        STORAGE,
        'compare',
        '0001',
        '0002',
        '0003',
        '--sort',
        'min',
        '--columns',
        'min,max',
        '--name',
        name,
        '--histogram',
        'foobar',
        '--csv',
        'foobar',
    )
    result.stderr.fnmatch_lines(['Generated csv: *foobar.csv'])
    LineMatcher(testdir.tmpdir.join('foobar.csv').readlines(cr=0)).fnmatch_lines(
        [
            'name,min,max',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.15628567*e-07,1.03186158*e-05',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.16902756*e-07,7.73929968*e-06',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.17314542*e-07,1.14473891*e-05',
            '',
        ]
    )
    result.stdout.fnmatch_lines(
        [
            '---*--- benchmark: 3 tests ---*---',
            'Name (time in ns) * Min * Max          ',
            '---*---',
            f'{name_pattern_generator(3)} * 215.6286 (1.0)      10*318.6159 (1.33)   ',
            f'{name_pattern_generator(2)} * 216.9028 (1.01)      7*739.2997 (1.0)    ',
            f'{name_pattern_generator(1)} * 217.3145 (1.01)     11*447.3891 (1.48)   ',
            '---*---',
            '',
            'Legend:',
            '  Outliers: 1 Standard Deviation from Mean; 1.5 IQR (InterQuartile Range) from 1st Quartile and 3rd Quartile.',
        ]
    )
    assert result.ret == 0


def test_compare_between(testdir):
    common_args = [
        'py.test-benchmark',
        '--storage',
        STORAGE,
        'compare',
        '--between=min,max',
        '--sort=min',
        '--name=short',
    ]
    # 2-source case: per-metric grouping with ref + delta
    result = testdir.run(*common_args, '0001', '0002')
    result.stdout.fnmatch_lines(
        [
            '---*--- benchmark: 1 tests, 2 sources ---*---',
            'Name (time in ns) *0001 Min*0002 Min*\u0394Min*0001 Max*0002 Max*\u0394Max',
            '---*---',
            'xfast_parametrized[[]0[]] *217.3145*216.9028*-0.2%*11*447.3891*7*739.2997*-32.4%',
            '---*---',
        ]
    )
    assert result.ret == 0

    # 3-source case: each non-reference source followed by its deltas, per metric
    result = testdir.run(*common_args, '0001', '0002', '0003')
    result.stdout.fnmatch_lines(
        [
            '---*--- benchmark: 1 tests, 3 sources ---*---',
            'Name (time in ns) *0001 Min*0002 Min*\u0394Min*0003 Min*\u0394Min*0001 Max*0002 Max*\u0394Max*0003 Max*\u0394Max',
            '---*---',
            'xfast_parametrized[[]0[]] *217.3145*216.9028*-0.2%*215.6286*-0.8%*11*447.3891*7*739.2997*-32.4%*10*318.6159*-9.9%',
            '---*---',
        ]
    )
    assert result.ret == 0


def test_compare_between_histogram_error(testdir):
    result = testdir.run(
        'py.test-benchmark',
        '--storage',
        STORAGE,
        'compare',
        '--between=min',
        '--histogram',
        'foobar',
        '0001',
        '0002',
    )
    result.stderr.fnmatch_lines(['*error: --between is not compatible with --histogram*'])
    assert result.ret != 0


def test_compare_between_columns_error(testdir):
    result = testdir.run(
        'py.test-benchmark',
        '--storage',
        STORAGE,
        'compare',
        '--between=min',
        '--columns=min,max',
        '0001',
        '0002',
    )
    result.stderr.fnmatch_lines(['*error: --between is not compatible with --columns*'])
    assert result.ret != 0


@pytest.mark.parametrize(
    ('name', 'name_pattern_generator', 'unit'),
    [
        ('short', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)', 's'),
        ('short', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)', 'ms'),
        ('short', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)', 'us'),
        ('short', lambda n: f'*xfast_parametrized[[]0[]] ({n:04}*)', 'ns'),
    ],
)
def test_compare_with_unit_scale(testdir, name, name_pattern_generator, unit):
    result = testdir.run(
        'py.test-benchmark',
        '--storage',
        STORAGE,
        'compare',
        '0001',
        '0002',
        '0003',
        '--sort',
        'min',
        '--columns',
        'min,max',
        '--name',
        name,
        '--histogram',
        'foobar',
        '--csv',
        'foobar',
        '--time-unit',
        unit,
    )
    result.stderr.fnmatch_lines(['Generated csv: *foobar.csv'])
    LineMatcher(testdir.tmpdir.join('foobar.csv').readlines(cr=0)).fnmatch_lines(
        [
            'name,min,max',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.15628567*e-07,1.03186158*e-05',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.16902756*e-07,7.73929968*e-06',
            'tests/test_normal.py::test_xfast_parametrized[[]0[]],2.17314542*e-07,1.14473891*e-05',
            '',
        ]
    )
    result.stdout.fnmatch_lines(
        [
            '---*--- benchmark: 3 tests ---*---',
            f'Name (time in {unit}) * Min * Max          ',
        ]
    )
    assert result.ret == 0


def test_compare_csv(testdir):
    test = testdir.makepyfile("""
    import pytest
    @pytest.mark.parametrize("arg", ["foo", "bar"])
    def test1(benchmark, arg):
        def func():
            print(arg)
        benchmark(func)
    def test2(benchmark):
        def func():
            print("foo")
        benchmark(func)
    """)
    result = testdir.runpytest_subprocess('--benchmark-autosave', test)
    result.stderr.fnmatch_lines(
        [
            'Saved benchmark data in: *',
        ]
    )
    result = testdir.run('py.test-benchmark', 'compare', '--csv')
    result.stderr.fnmatch_lines(['Generated csv: *.csv'])


def test_compare_filter(testdir):
    test = testdir.makepyfile("""
    import pytest
    @pytest.mark.parametrize("arg", ["foo", "bar"])
    def test_alpha(benchmark, arg):
        benchmark(lambda: None)
    def test_beta(benchmark):
        benchmark(lambda: None)
    """)
    result = testdir.runpytest_subprocess('--benchmark-autosave', test)
    result.stderr.fnmatch_lines(['Saved benchmark data in: *'])

    # Filter to only test_alpha benchmarks
    result = testdir.run('py.test-benchmark', 'compare', '-k', 'alpha', '--columns', 'min,max')
    result.stdout.fnmatch_lines(['*benchmark: 2 tests*'])
    assert 'test_beta' not in result.stdout.str()

    # Filter with "not" expression
    result = testdir.run('py.test-benchmark', 'compare', '-k', 'not alpha', '--columns', 'min,max')
    result.stdout.fnmatch_lines(['*benchmark: 1 tests*'])
    assert 'test_alpha' not in result.stdout.str()

    # Filter with "and" expression
    result = testdir.run('py.test-benchmark', 'compare', '-k', 'alpha and foo', '--columns', 'min,max')
    result.stdout.fnmatch_lines(['*benchmark: 1 tests*'])
    assert 'bar' not in result.stdout.str()

    # No filter shows all
    result = testdir.run('py.test-benchmark', 'compare', '--columns', 'min,max')
    result.stdout.fnmatch_lines(['*benchmark: 3 tests*'])


def test_compare_fail(testdir):
    def save(filename, mean):
        run = json.loads(next(STORAGE.glob('0001_*.json')).read_text(encoding='utf8'))
        bench = run['benchmarks'][0]
        bench['stats']['mean'] = mean
        run['benchmarks'].append(
            {**bench, 'fullname': 'other.py::test_control', 'name': 'test_control', 'stats': {**bench['stats'], 'mean': 2}}
        )
        filename.write_text(json.dumps(run), encoding='utf8')

    save(Path('baseline.json'), 1)
    save(Path('candidate.json'), 1.25)
    args = ['py.test-benchmark', 'compare', 'baseline.json', 'candidate.json']
    result = testdir.run(*args, '--fail=mean:25%', '--fail=mean:0.24')
    assert result.ret == 1
    result.stdout.fnmatch_lines(['*benchmark: 4 tests*'])
    result.stderr.fnmatch_lines(['*Performance has regressed:*', '*test_xfast_parametrized*DifferenceRegressionCheck*'])
    assert 'PercentageRegressionCheck' not in result.stderr.str()
    assert testdir.run(*args, '--fail=mean:25%').ret == 0
    assert testdir.run(*args, '--fail=mean:24%').ret == 1
    assert testdir.run(*args, '--fail=mean:1%', '-k', 'control').ret == 0
    assert testdir.run('py.test-benchmark', 'compare', 'candidate.json', 'baseline.json', '--fail=mean:1%').ret == 0

    # A candidate-only test sorts first after grouping. It must not make the candidate the reference.
    candidate = json.loads(Path('candidate.json').read_text(encoding='utf8'))
    candidate['benchmarks'].append({**candidate['benchmarks'][0], 'name': 'test_added', 'fullname': 'other.py::test_added'})
    Path('candidate.json').write_text(json.dumps(candidate), encoding='utf8')
    result = testdir.run(*args, '--between=mean', '--fail=mean:24%')
    assert result.ret == 1
    result.stdout.fnmatch_lines(['*baseline*Mean*candidate*Mean*', '*test_xfast_parametrized*+25.0%*', '*test_added*N/A*'])


@pytest.mark.parametrize('args', [('0001',), ('0001', '0001'), ('0001', '000'), ('0001', '0002', '-k', 'missing')])
def test_compare_fail_invalid_runs(testdir, args):
    result = testdir.run('py.test-benchmark', '--storage', STORAGE, 'compare', *args, '--fail=mean:1%')
    assert result.ret == 2
    result.stderr.fnmatch_lines(['*error: --fail requires*'])


def test_compare_fail_same_file(testdir):
    Path('runs').mkdir()
    filename = Path('runs/0001_sample.json')
    filename.write_bytes(next(STORAGE.glob('0001_*.json')).read_bytes())
    result = testdir.run('py.test-benchmark', '--storage', 'runs', 'compare', '0001', filename, '--fail=mean:1%')
    assert result.ret == 2
    result.stderr.fnmatch_lines(['*error: --fail requires two distinct runs'])

    # An identically named file outside the storage directory is a separate run.
    Path(filename.name).write_bytes(filename.read_bytes())
    result = testdir.run('py.test-benchmark', '--storage', 'runs', 'compare', '0001', filename.name, '--fail=mean:1%')
    assert result.ret == 0
