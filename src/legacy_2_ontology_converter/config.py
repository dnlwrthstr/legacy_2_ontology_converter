from pydantic import BaseModel
from pathlib import Path


class Settings(BaseModel):
    """Project configuration sourced from environment variables.

    Currently we only need the optional SZKB_DIR to locate CSV files. If not provided,
    the code falls back to the repository's ./data/szkb directory.
    """

    # Default to the project root's data/szkb directory
    # __file__ = .../src/legacy_2_ontology_converter/config.py
    # parents[0]=legacy_2_ontology_converter, [1]=src, [2]=project_root
    szkb_dir: str | None = str(Path(__file__).resolve().parents[2] / "data" / "szkb")


settings = Settings()
