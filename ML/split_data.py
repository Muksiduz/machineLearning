from collections import defaultdict
import random
import re
import shutil
from pathlib import Path

# Configuration (resolved relative to this script inside ML/)
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_data"
DATASET_DIR = BASE_DIR / "dataset"
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png"}
SEED = 42

# Split ratios (70% train / 15% validation / 15% test)
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15


def group_key(file_path: Path) -> str:
    """Group an original image and any *_augN copies so they stay in the same split."""
    return re.sub(r"_aug\d+$", "", file_path.stem, flags=re.IGNORECASE)


def split_data():
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"'{RAW_DIR}' not found.")

    # Wipe existing dataset folder so old classes are completely removed
    if DATASET_DIR.exists():
        shutil.rmtree(DATASET_DIR)

    random.seed(SEED)
    class_dirs = sorted([d for d in RAW_DIR.iterdir() if d.is_dir()])

    if not class_dirs:
        raise RuntimeError(f"No class folders found inside '{RAW_DIR}'.")

    print(f"{'Class':<36} | {'Total':<6} | {'Train':<6} | {'Val':<6} | {'Test':<6}")
    print("-" * 72)

    for class_dir in class_dirs:
        images = sorted([
            f
            for f in class_dir.iterdir()
            if f.is_file() and f.suffix.lower() in VALID_EXTENSIONS
        ])

        groups_map: dict[str, list[Path]] = defaultdict(list)
        for img in images:
            groups_map[group_key(img)].append(img)

        groups = list(groups_map.values())
        random.shuffle(groups)

        n_groups = len(groups)
        train_end = int(n_groups * TRAIN_RATIO)
        val_end = train_end + int(n_groups * VAL_RATIO)

        splits = {
            "train": [f for g in groups[:train_end] for f in g],
            "validation": [f for g in groups[train_end:val_end] for f in g],
            "test": [f for g in groups[val_end:] for f in g],
        }

        for split_name, files in splits.items():
            target_dir = DATASET_DIR / split_name / class_dir.name
            target_dir.mkdir(parents=True, exist_ok=True)
            for file_path in files:
                shutil.copy2(file_path, target_dir / file_path.name)

        print(
            f"{class_dir.name:<36} | {len(images):<6} | {len(splits['train']):<6} |"
            f" {len(splits['validation']):<6} | {len(splits['test']):<6}"
        )

    print("\nDataset successfully built at:", DATASET_DIR.resolve())


if __name__ == "__main__":
    split_data()
