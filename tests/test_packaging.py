"""Tests for dataset compaction arguments and release packaging."""

import json
import sys
import tarfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from generator.compact import compact_dataset, dataset_height
from generator.errors import ConfigError
from package import is_excluded, package_dataset


class TestDatasetHeight:
    """Test reading the chain height from a dataset directory name."""

    @pytest.mark.parametrize("name,height", [("regtest-200", 200), ("regtest-40000", 40000)])
    def test_height_from_name(self, name, height):
        assert dataset_height(Path("/data") / name) == height

    @pytest.mark.parametrize("name", ["regtest-mn", "regtest", "data", "regtest-200-copy"])
    def test_unknown_name_rejected(self, name):
        with pytest.raises(ConfigError):
            dataset_height(Path("/data") / name)


class TestCompactDataset:
    """Test compaction checks that run before dashd starts."""

    def test_masternode_dataset_requires_mocktime(self, tmp_path):
        """A masternode network dataset is refused without its mocktime."""
        dataset = tmp_path / "regtest-mn"
        dataset.mkdir()
        (dataset / "network.json").write_text(json.dumps({"chain_height": 406}))
        with pytest.raises(ConfigError, match="mocktime"):
            compact_dataset("/nonexistent/dashd", dataset)


class TestPackaging:
    """Test the release archive contents."""

    @pytest.mark.parametrize("name", ["debug.log", ".DS_Store", "._blocks", "._wallet.json"])
    def test_excluded_names(self, name):
        assert is_excluded(name)

    @pytest.mark.parametrize("name", ["blk00000.dat", "000003.log", "db.log", "wallet.json", "network.json"])
    def test_kept_names(self, name):
        assert not is_excluded(name)

    def test_archive_contents(self, tmp_path):
        """The archive keeps the dataset files and drops logs and macOS metadata."""
        dataset = tmp_path / "regtest-200"
        kept = [
            "regtest/blocks/blk00000.dat",
            "regtest/chainstate/000005.ldb",
            "regtest/chainstate/000006.log",
            "regtest/wallet/db.log",
            "wallets/wallet.json",
        ]
        dropped = ["regtest/debug.log", "regtest/._blocks", "._regtest", ".DS_Store", "regtest/blocks/._blk00000.dat"]
        for relpath in kept + dropped:
            path = dataset / relpath
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"x")

        output_dir = tmp_path / "dist"
        output_dir.mkdir()
        archive = package_dataset(dataset, output_dir)

        assert archive == output_dir / "regtest-200.tar.gz"
        with tarfile.open(archive) as tar:
            members = tar.getmembers()
        files = sorted(m.name for m in members if m.isfile())
        assert files == sorted(f"regtest-200/{relpath}" for relpath in kept)
        assert all(m.uid == 0 and m.gid == 0 and m.uname == "" and m.gname == "" for m in members)

    def test_dataset_given_as_dot(self, tmp_path, monkeypatch):
        """A dataset given as `.` is archived under its directory name."""
        dataset = tmp_path / "regtest-200"
        (dataset / "regtest").mkdir(parents=True)
        (dataset / "regtest" / "blk00000.dat").write_bytes(b"x")
        monkeypatch.chdir(dataset)

        archive = package_dataset(Path("."), tmp_path)

        assert archive == tmp_path / "regtest-200.tar.gz"
        with tarfile.open(archive) as tar:
            assert "regtest-200/regtest/blk00000.dat" in tar.getnames()
