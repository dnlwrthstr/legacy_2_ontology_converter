from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from .config import settings
from .converters import load_all_szkb
from .converters.szkb_converter import (
    convert_and_write_instruments,
    convert_and_write_instrument_types,
    convert_and_write_listings,
    convert_and_write_trading_venues,
    convert_and_write_quotes,
    convert_and_write_cross_rates,
)
from .converters.szkb.bonds import convert_and_write_bonds
from .converters.szkb.equities import convert_and_write_equities
from .converters.szkb.options import convert_and_write_options
from .converters.szkb.otc_options import convert_and_write_otc_options
from .converters.szkb.swaptions import convert_and_write_swaptions
from .converters.szkb.warrants import convert_and_write_warrants
from .converters.szkb.option_like import convert_and_write_option_like


app = typer.Typer(no_args_is_help=True, help="CLI utilities for loading legacy SZKB CSV datasets.")


def _resolve_data_dir(cli_dir: Optional[Path]) -> Optional[Path]:
    """Resolve data directory from CLI option or SZKB_DIR env (via settings)."""
    if cli_dir is not None:
        return cli_dir
    if settings.szkb_dir:
        return Path(settings.szkb_dir)
    return None


@app.command(help="Load all SZKB datasets and print number of records per dataset.")
def counts(
    data_dir: Optional[Path] = typer.Option(
        None,
        "--data-dir",
        "-d",
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        help="Root directory containing SZKB CSV files. Defaults to SZKB_DIR env or ./data/szkb.",
    )
):
    resolved = _resolve_data_dir(data_dir)
    datasets = load_all_szkb(resolved)
    for name, items in datasets.items():
        typer.echo(f"{name}: {len(items)} records")


@app.command(help="Convert a specific SZKB CSV into internal format and write CSV output.")
def convert(
    dataset: str = typer.Argument(
        ...,
        metavar="DATASET",
        help=(
            "Name of the dataset to convert. Supported: "
            "instruments_complete, bonds, equities, options, otc_options, swaptions, warrants, option_like, instrument_types, "
            "listings_complete, trading_places, quotes, cross_rates"
        ),
    ),
    data_dir: Optional[Path] = typer.Option(
        None,
        "--data-dir",
        "-d",
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        help="Root directory containing SZKB CSV files. Defaults to SZKB_DIR env or ./data/szkb.",
    ),
    output_dir: Optional[Path] = typer.Option(
        None,
        "--output-dir",
        "-o",
        file_okay=False,
        dir_okay=True,
        writable=True,
        help="Directory to write converted CSVs into. Defaults to <data_dir>/neo4j.",
    ),
):
    resolved_in = _resolve_data_dir(data_dir)
    ds = dataset.strip().lower().replace("-", "_")
    if ds in {"instruments_complete", "instrument", "instruments"}:
        path = convert_and_write_instruments(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted instruments_complete -> {path}")
        return

    if ds in {"bonds", "bond"}:
        path = convert_and_write_bonds(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted bonds -> {path}")
        return

    if ds in {"equities", "equity", "stocks", "stock"}:
        path = convert_and_write_equities(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted equities -> {path}")
        return

    if ds in {"options", "option", "opts"}:
        path = convert_and_write_options(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted options -> {path}")
        return

    if ds in {"otc_options", "otc-options", "otcoption", "otcoptions"}:
        path = convert_and_write_otc_options(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted otc_options -> {path}")
        return

    if ds in {"swaptions", "swaption"}:
        path = convert_and_write_swaptions(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted swaptions -> {path}")
        return

    if ds in {"warrants", "warrant", "optionsschein"}:
        path = convert_and_write_warrants(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted warrants -> {path}")
        return

    if ds in {"option_like", "option-like", "options_like", "optionlike"}:
        path = convert_and_write_option_like(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted option_like -> {path}")
        return

    if ds in {"instrument_types", "instrument_type", "types"}:
        path = convert_and_write_instrument_types(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted instrument_types -> {path}")
        return

    if ds in {"listings_complete", "listings", "listing"}:
        path = convert_and_write_listings(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted listings_complete -> {path}")
        return

    if ds in {"trading_places", "trading_place", "trading_venues", "trading_venue", "trading"}:
        path = convert_and_write_trading_venues(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted trading_places -> {path}")
        return

    if ds in {"quotes", "quote"}:
        path = convert_and_write_quotes(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted quotes -> {path}")
        return

    if ds in {"cross_rates", "cross_rate", "fx", "rates", "cross"}:
        path = convert_and_write_cross_rates(data_dir=resolved_in, output_dir=output_dir)
        typer.echo(f"Converted cross_rates -> {path}")
        return

    raise typer.BadParameter(
        (
            f"Unsupported dataset '{dataset}'. Supported values: "
            f"instruments_complete, bonds, equities, options, otc_options, swaptions, warrants, option_like, instrument_types, "
            f"listings_complete, trading_places, quotes, cross_rates"
        ),
        param_hint=["DATASET"],
    )


if __name__ == "__main__":
    app()
