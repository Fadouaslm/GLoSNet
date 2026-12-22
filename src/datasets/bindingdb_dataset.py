"""BindingDB Kd benchmark dataset from the BALM benchmark collection."""

import pandas as pd
from datasets import load_dataset

from src.datasets.split_utils import (
    create_scaffold_split_dti,
    split_cold,
    split_random,
)


class BindingDBDataset:
    def __init__(self, dataset_name="BindingDB_filtered", harmonize_affinities_mode=None, **kwargs):
        self.data = load_dataset(
            "BALM/BALM-benchmark", dataset_name, split="train"
        ).to_pandas()
        required = {"Drug", "Target", "Y"}
        missing = required.difference(self.data.columns)
        if missing:
            raise ValueError(f"BindingDB dataset is missing columns: {sorted(missing)}")

        self.data = self.data.dropna(subset=["Drug", "Target", "Y"]).copy()
        group_cols = [c for c in ("Drug_ID", "Drug", "Target_ID", "Target") if c in self.data]
        if group_cols:
            self.data = self.data.groupby(group_cols, as_index=False, dropna=False)["Y"].max()
        self.data = self.data.reset_index(drop=True)
        self.data["protein_ori_sequences"] = self.data["Target"]
        self.data["ligand_smiles"] = self.data["Drug"]
        self.y = self.data["Y"].to_numpy()

    def get_split(self, method="random", frac=(0.7, 0.2, 0.1), seed=42, column_name="Drug"):
        if method == "random":
            return split_random(self.data, seed, frac)
        if method == "scaffold":
            return create_scaffold_split_dti(self.data, seed, frac, column_name)
        if method == "cold_drug":
            return split_cold(self.data, seed, frac, "Drug")
        if method == "cold_target":
            return split_cold(self.data, seed, frac, "Target")
        if method in ("cold_both", "cold_drug_target"):
            return split_cold(self.data, seed, frac, ["Drug", "Target"])
        if method == "original":
            return {"train": None, "valid": None, "test": self.data.copy()}
        raise ValueError(f"Unknown split method: {method}")
