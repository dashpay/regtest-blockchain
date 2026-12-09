"""
Dataset Compaction

dashd keeps its last LevelDB writes in write-ahead logs, and every later start
replays them before it answers RPC. Starting and cleanly stopping dashd once
more on an exported datadir turns those logs into table files.
"""

import json
import re
from pathlib import Path

from .errors import ConfigError, GeneratorError
from .masternode_network import MasternodeNode, find_free_port

# Without -blockfilterindex=1 the filter index is never opened, so its log would stay.
COMPACT_ARGS = ["-listen=0", "-connect=0", "-disablewallet=1", "-blockfilterindex=1"]


def compact_datadir(dashd_path: str, datadir: Path, extra_args: list[str], expected_height: int) -> None:
    """Compact the LevelDB databases of one datadir and remove its debug.log."""
    # dashd runs with the datadir as its working directory, so a relative path would resolve twice.
    datadir = Path(datadir).resolve()
    rpc_port = find_free_port()
    node = MasternodeNode(
        name=f"dashd ({datadir.name})",
        dashd_path=dashd_path,
        datadir=datadir,
        rpc_port=rpc_port,
        p2p_port=find_free_port(rpc_port + 1),
        extra_args=[*extra_args, *COMPACT_ARGS],
    )
    node.start()
    try:
        height = node.rpc.call("getblockcount")
        node.stop_cleanly()
    finally:
        node.stop()
    # A wrong path starts a fresh chain at height 0 instead of failing.
    if height != expected_height:
        raise GeneratorError(f"{datadir} has height {height}, expected {expected_height}")
    (datadir / "regtest" / "debug.log").unlink(missing_ok=True)


def dataset_height(dataset_dir: Path) -> int:
    """Return the chain height a single-node dataset is named after (`regtest-<height>`)."""
    match = re.fullmatch(r"regtest-(\d+)", Path(dataset_dir).name)
    if not match:
        raise ConfigError(f"Cannot tell the chain height of {dataset_dir}, expected a regtest-<height> directory")
    return int(match.group(1))


def compact_dataset(dashd_path: str, dataset_dir: Path, mocktime: int | None = None) -> None:
    """Compact every datadir of an exported dataset.

    A masternode network dataset needs the mocktime it was generated with. On the real
    clock, dashd drops the mempool transactions of the 2014 regtest chain as expired.
    """
    dataset_dir = Path(dataset_dir)
    network_file = dataset_dir / "network.json"
    if not network_file.exists():
        compact_datadir(dashd_path, dataset_dir, [], dataset_height(dataset_dir))
        return

    if mocktime is None:
        raise ConfigError(f"{dataset_dir} is a masternode network dataset, it needs its mocktime")
    with open(network_file) as f:
        metadata = json.load(f)

    shared_args = [
        *metadata["dashd_extra_args"],
        f"-sporkkey={metadata['spork_private_key']}",
        f"-mocktime={mocktime}",
    ]
    height = metadata["chain_height"]
    compact_datadir(dashd_path, dataset_dir / metadata["controller"]["datadir"], shared_args, height)
    for mn in metadata["masternodes"]:
        mn_args = [*shared_args, "-txindex=1", f"-masternodeblsprivkey={mn['bls_private_key']}"]
        compact_datadir(dashd_path, dataset_dir / mn["datadir"], mn_args, height)
