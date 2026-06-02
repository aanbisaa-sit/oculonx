"""Unit tests for configuration loading."""

import pytest
import tempfile
import yaml
import os


class TestConfig:
    def test_load_yaml(self):
        config = {"server": {"port": 8080}, "cameras": []}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump(config, f)
            f.flush()
            
            with open(f.name) as rf:
                loaded = yaml.safe_load(f.name is not None and open(f.name).read() or "")
            
            os.unlink(f.name)
