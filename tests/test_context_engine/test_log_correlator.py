from ibrs.context_engine.log_correlator import LogCorrelator


def test_parse_log_entries(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    assert len(entries) == 4


def test_parse_log_levels(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    levels = [e.level for e in entries]
    assert "INFO" in levels
    assert "ERROR" in levels


def test_parse_log_sources(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    sources = [e.source for e in entries]
    assert "utils" in sources
    assert "app" in sources


def test_extract_patterns(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    assert len(patterns) > 0
    pattern_strs = [p.pattern for p in patterns]
    assert any("Validation failed" in p for p in pattern_strs)


def test_extract_error_patterns(sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    error_patterns = [p for p in patterns if p.level == "ERROR"]
    assert len(error_patterns) > 0


def test_correlate_logs_to_files(sample_repo, sample_log_file):
    correlator = LogCorrelator()
    entries = correlator.parse_log_file(sample_log_file)
    patterns = correlator.extract_patterns(entries)
    correlations = correlator.correlate_to_source(patterns, sample_repo)
    files_mentioned = [c.source_file for c in correlations if c.source_file]
    assert any("utils" in f for f in files_mentioned)
